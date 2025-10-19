import tkinter as tk
from tkinter import ttk, messagebox
from shared.protocol import Protocol
from client.client import GameClient


class GameUI:
    def __init__(self, client: GameClient):
        self.client = client
        self.root = tk.Tk()
        self.logged_in = False
        self.current_game = None
        self.game_buttons = []
        self._game_over_shown = False
        self.setup_ui()

    def setup_ui(self):
        self.root.title("🎮 Jogo da Velha Multiplayer")
        self.root.geometry("600x500")

        # --- Frame Login ---
        self.login_frame = ttk.Frame(self.root, padding="10")
        self.login_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))

        ttk.Label(self.login_frame, text="Username:").grid(row=0, column=0, sticky=tk.W)
        self.username_entry = ttk.Entry(self.login_frame, width=20)
        self.username_entry.grid(row=0, column=1, padx=5)
        self.username_entry.focus()

        ttk.Label(self.login_frame, text="Password:").grid(row=1, column=0, sticky=tk.W)
        self.password_entry = ttk.Entry(self.login_frame, width=20, show="*")
        self.password_entry.grid(row=1, column=1, padx=5)

        ttk.Button(self.login_frame, text="Registrar", command=self.register).grid(row=2, column=0, pady=5)
        ttk.Button(self.login_frame, text="Login", command=self.login).grid(row=2, column=1, pady=5)

        # --- Frame Principal ---
        self.main_frame = ttk.Frame(self.root, padding="10")

        ttk.Label(self.main_frame, text="Jogadores Online:").grid(row=0, column=0, sticky=tk.W)
        self.users_listbox = tk.Listbox(self.main_frame, width=20, height=10)
        self.users_listbox.grid(row=1, column=0, rowspan=4, padx=5, pady=5, sticky=(tk.W, tk.E, tk.N, tk.S))

        ttk.Button(self.main_frame, text="Atualizar Lista", command=self.refresh_users).grid(row=5, column=0, pady=5)
        ttk.Button(self.main_frame, text="Convidar", command=self.send_invite).grid(row=6, column=0, pady=5)

        self.game_frame = ttk.LabelFrame(self.main_frame, text="Jogo da Velha", padding="10")
        self.game_frame.grid(row=0, column=1, rowspan=7, padx=10, pady=5, sticky=(tk.W, tk.E, tk.N, tk.S))

        self.setup_game_board()

        self.status_label = ttk.Label(self.main_frame, text="Desconectado")
        self.status_label.grid(row=7, column=0, columnspan=2, pady=10)

        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        self.main_frame.columnconfigure(1, weight=1)
        self.main_frame.rowconfigure(1, weight=1)

    def setup_game_board(self):
        self.game_buttons = []
        for i in range(3):
            row = []
            for j in range(3):
                btn = tk.Button(self.game_frame, text=' ', font=('Arial', 20), width=4, height=2,
                                command=lambda r=i, c=j: self.make_move(r, c))
                btn.grid(row=i, column=j, padx=2, pady=2)
                btn.config(state='disabled')
                row.append(btn)
            self.game_buttons.append(row)

        self.current_player_label = ttk.Label(self.game_frame, text="Aguardando jogo...", font=('Arial', 12))
        self.current_player_label.grid(row=3, column=0, columnspan=3, pady=10)

    # --- LOGIN / REGISTRO ---
    def register(self):
        username = self.username_entry.get().strip()
        password = self.password_entry.get().strip()
        if not username or not password:
            messagebox.showerror("Erro", "Preencha username e password")
            return
        self.client.send_message(Protocol.REGISTER, username=username, password=password)

    def login(self):
        username = self.username_entry.get().strip()
        password = self.password_entry.get().strip()
        if not username or not password:
            messagebox.showerror("Erro", "Preencha username e password")
            return
        self.client.username = username
        self.client.send_message(Protocol.LOGIN, username=username, password=password)

    def on_login_success(self, message, online_users):
        self.logged_in = True
        self.login_frame.grid_remove()
        self.main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        self.status_label.config(text=f"Conectado como: {self.client.username}")
        self.update_online_users(online_users)
        messagebox.showinfo("Sucesso", message)

    def on_disconnect(self):
        messagebox.showerror("Conexão", "Desconectado do servidor")
        self.root.quit()

    # --- USUÁRIOS ---
    def refresh_users(self):
        self.client.send_message(Protocol.USERS_ONLINE)

    def update_online_users(self, users):
        self.users_listbox.delete(0, tk.END)
        for u in users:
            if u != self.client.username:
                self.users_listbox.insert(tk.END, u)

    def send_invite(self):
        sel = self.users_listbox.curselection()
        if not sel:
            messagebox.showerror("Erro", "Selecione um usuário")
            return
        to_user = self.users_listbox.get(sel[0])
        self.client.send_message(Protocol.INVITE, from_user=self.client.username, to_user=to_user)

    # --- JOGO ---
    def start_game(self, game_data):
        self.current_game = game_data.get('game_id')
        self._game_over_shown = False
        self.update_game_state(game_data)

    def update_game_state(self, game_data):
        board = game_data.get('board', [[' ',' ',' '],[' ',' ',' '],[' ',' ',' ']])
        current_player = game_data.get('current_player')
        players = game_data.get('players', [])
        game_over = game_data.get('game_over', False)
        winner = game_data.get('winner')

        # Atualizar visual
        for i in range(3):
            for j in range(3):
                self.game_buttons[i][j]['text'] = board[i][j]
                self.game_buttons[i][j]['state'] = 'normal' if board[i][j]==' ' and current_player==self.client.username else 'disabled'

        # Símbolos
        my_symbol = 'X' if self.client.username == players[0] else 'O'
        opponent = players[1] if self.client.username == players[0] else players[0]

        # Verificar fim de jogo
        if game_over:
            if winner == 'Draw':
                self.current_player_label.config(text="Empate!")
                if not self._game_over_shown:
                    messagebox.showinfo("Fim de Jogo", "O jogo terminou em empate!")
                    self._game_over_shown = True
            else:
                self.current_player_label.config(text=f"Vencedor: {winner}")
                if not self._game_over_shown:
                    messagebox.showinfo("Fim de Jogo", f"{winner} venceu!")
                    self._game_over_shown = True
        else:
            # Atualizar turno
            if current_player == self.client.username:
                self.current_player_label.config(text=f"Sua vez! (Você é '{my_symbol}')")
            else:
                self.current_player_label.config(text=f"Vez de {opponent} (Você é '{my_symbol}')")

    def make_move(self, row, col):
        if self.current_game:
            self.client.send_message(
                Protocol.GAME_MOVE,
                username=self.client.username,
                game_id=self.current_game,
                row=row, col=col
            )

    def handle_server_message(self, message):
        msg_type = message.get('type')
        if msg_type == Protocol.LOGIN_SUCCESS:
            self.on_login_success(message.get('message'), message.get('online_users', []))
        elif msg_type == Protocol.ERROR:
            messagebox.showerror("Erro", message.get('message', 'Erro desconhecido'))
        elif msg_type == Protocol.USERS_ONLINE:
            self.update_online_users(message.get('users', []))
        elif msg_type == Protocol.INVITE:
            from_user = message.get('from_user')
            if from_user:
                res = messagebox.askyesno("Convite de Jogo", f"{from_user} convidou você. Aceitar?")
                if res:
                    self.client.send_message(Protocol.INVITE_ACCEPT, username=self.client.username, from_user=from_user)
                else:
                    self.client.send_message(Protocol.INVITE_REJECT, username=self.client.username, from_user=from_user)
        elif msg_type in [Protocol.GAME_START, Protocol.GAME_STATE]:
            self.start_game(message)
        elif msg_type == Protocol.GAME_OVER:
            self.start_game(message)

    def run(self):
        self.root.mainloop()
