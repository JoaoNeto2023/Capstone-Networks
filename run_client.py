from client.ui import GameUI
from client.client import GameClient

if __name__ == "__main__":
    client = GameClient()
    if client.connect(host="127.0.0.1", port=8888):
        gui = GameUI(client)
        client.ui = gui
        gui.run()
    else:
        print("Não foi possível conectar ao servidor.")
