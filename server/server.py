import socket
import threading
from shared.protocol import Protocol

clients = {}
games = {}  # game_id -> {'players': [user1, user2], 'board': [[' ',' ',' '],...], 'turn': 0}

def broadcast_users():
    users = list(clients.keys())
    for c in clients.values():
        try:
            c['socket'].send(Protocol.create_message(Protocol.USERS_ONLINE, users=users))
        except:
            pass

def handle_client(conn, addr):
    username = None
    try:
        while True:
            data = conn.recv(4096)
            if not data:
                break
            try:
                msg = Protocol.parse_message(data)
                msg_type = msg.get('type')

                # --- REGISTRO ---
                if msg_type == Protocol.REGISTER:
                    username = msg.get('username')
                    password = msg.get('password')
                    clients[username] = {'socket': conn, 'addr': addr, 'password': password}
                    conn.send(Protocol.create_message(
                        Protocol.LOGIN_SUCCESS,
                        username=username,
                        message="Registrado e logado!",
                        online_users=list(clients.keys())
                    ))

                # --- LOGIN ---
                elif msg_type == Protocol.LOGIN:
                    username = msg.get('username')
                    password = msg.get('password')
                    if username in clients and clients[username]['password'] != password:
                        conn.send(Protocol.create_message(Protocol.ERROR, message="Senha incorreta"))
                        continue
                    clients[username] = {'socket': conn, 'addr': addr, 'password': password}
                    conn.send(Protocol.create_message(
                        Protocol.LOGIN_SUCCESS,
                        username=username,
                        message="Login bem-sucedido!",
                        online_users=list(clients.keys())
                    ))

                # --- USUÁRIOS ONLINE ---
                elif msg_type == Protocol.USERS_ONLINE:
                    conn.send(Protocol.create_message(Protocol.USERS_ONLINE, users=list(clients.keys())))

                # --- CONVITE ---
                elif msg_type == Protocol.INVITE:
                    to_user = msg.get('to_user')
                    if to_user in clients:
                        clients[to_user]['socket'].send(Protocol.create_message(
                            Protocol.INVITE,
                            from_user=username
                        ))

                elif msg_type == Protocol.INVITE_ACCEPT:
                    from_user = msg.get('from_user')
                    game_id = f"{from_user}_{username}"
                    board = [[' ']*3 for _ in range(3)]
                    games[game_id] = {'players':[from_user, username], 'board': board, 'turn':0}
                    for p in [from_user, username]:
                        clients[p]['socket'].send(Protocol.create_message(
                            Protocol.GAME_START,
                            game_id=game_id,
                            board=board,
                            players=[from_user, username],
                            current_player=from_user,
                            game_over=False
                        ))

                elif msg_type == Protocol.GAME_MOVE:
                    game_id = msg.get('game_id')
                    row = msg.get('row')
                    col = msg.get('col')
                    game = games.get(game_id)
                    if game:
                        if game['board'][row][col] == ' ':
                            symbol = 'X' if username == game['players'][0] else 'O'
                            game['board'][row][col] = symbol

                            # Verifica fim de jogo
                            winner = check_winner(game['board'])
                            game_over = winner is not None or all(cell != ' ' for r in game['board'] for cell in r)

                            # Determina jogador atual antes de incrementar turno
                            current_player = game['players'][game['turn'] % 2]

                            # Envia estado para ambos os jogadores
                            for p in game['players']:
                                clients[p]['socket'].send(Protocol.create_message(
                                    Protocol.GAME_STATE,
                                    game_id=game_id,
                                    board=game['board'],
                                    players=game['players'],
                                    current_player=current_player,
                                    game_over=game_over,
                                    winner=winner if winner else 'Draw' if game_over else None
                                ))

                            # Incrementa turno após enviar
                            game['turn'] += 1

            except Exception as e:
                print(f"Erro no handle_client: {e}")
    except Exception as e:
        print(f"Conexão encerrada: {e}")
    finally:
        if username and username in clients:
            del clients[username]
            broadcast_users()
        conn.close()

def check_winner(board):
    # Linhas e colunas
    for i in range(3):
        if board[i][0]==board[i][1]==board[i][2]!=' ':
            return board[i][0]
        if board[0][i]==board[1][i]==board[2][i]!=' ':
            return board[0][i]
    # Diagonais
    if board[0][0]==board[1][1]==board[2][2]!=' ':
        return board[0][0]
    if board[0][2]==board[1][1]==board[2][0]!=' ':
        return board[0][2]
    return None

def start_server(host='0.0.0.0', port=8888):
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.bind((host, port))
    s.listen()
    print(f"Servidor iniciado em {host}:{port}")
    while True:
        conn, addr = s.accept()
        threading.Thread(target=handle_client, args=(conn, addr), daemon=True).start()

if __name__ == "__main__":
    start_server()
