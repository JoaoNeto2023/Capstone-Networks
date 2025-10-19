import json

class Protocol:
    # Tipos de mensagens
    REGISTER = "REGISTER"
    LOGIN = "LOGIN"
    LOGIN_SUCCESS = "LOGIN_SUCCESS"
    ERROR = "ERROR"
    USERS_ONLINE = "USERS_ONLINE"
    INVITE = "INVITE"
    INVITE_ACCEPT = "INVITE_ACCEPT"
    INVITE_REJECT = "INVITE_REJECT"
    GAME_START = "GAME_START"
    GAME_MOVE = "GAME_MOVE"
    GAME_STATE = "GAME_STATE"
    GAME_OVER = "GAME_OVER"

    @staticmethod
    def create_message(msg_type, **kwargs):
        data = {"type": msg_type}
        data.update(kwargs)
        return (json.dumps(data) + "\n").encode("utf-8")  # Delimitador de linha

    @staticmethod
    def parse_message(msg_bytes):
        msg_str = msg_bytes.decode("utf-8").strip()
        return json.loads(msg_str)
