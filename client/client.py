import socket
import threading
import json
from tkinter import messagebox
from shared.protocol import Protocol

class GameClient:
    def __init__(self):
        self.socket = None
        self.connected = False
        self.username = None
        self.current_game = None
        self.ui = None

    def connect(self, host='localhost', port=8888):
        try:
            self.socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.socket.connect((host, port))
            self.connected = True
            threading.Thread(target=self.receive_messages, daemon=True).start()
            print("Conectado ao servidor!")
            return True
        except Exception as e:
            print(f"Erro ao conectar: {e}")
            return False

    def send_message(self, message_type, **kwargs):
        if self.connected:
            try:
                msg = Protocol.create_message(message_type, **kwargs)
                self.socket.send(msg)
            except Exception as e:
                print(f"Erro ao enviar mensagem: {e}")

    def receive_messages(self):
        while self.connected:
            try:
                data = self.socket.recv(4096)
                if not data:
                    break
                message = Protocol.parse_message(data)
                if self.ui:
                    self.ui.handle_server_message(message)
            except:
                break
        self.connected = False
        if self.ui:
            self.ui.on_disconnect()

    def disconnect(self):
        self.connected = False
        try:
            self.socket.close()
        except:
            pass
