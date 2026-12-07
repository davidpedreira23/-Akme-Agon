"""Akme-Agon: aplicativo de desktop (janela própria + banco SQLite local).

Abre o site numa janela do programa, sem navegador e sem CMD.
Os dados ficam em %APPDATA%\\Akme-Agon\\estudo.db.
"""
import os
import shutil
import sys
import threading
from http.server import ThreadingHTTPServer

import webview

import server


def resource_dir():
    # pasta onde o index.html está (dentro do .exe ou ao lado do script)
    return getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))


def exe_dir():
    if getattr(sys, "frozen", False):
        return os.path.dirname(sys.executable)
    return os.path.dirname(os.path.abspath(__file__))


def data_dir():
    root = os.environ.get("APPDATA") or os.path.join(os.path.expanduser("~"), ".config")
    path = os.path.join(root, "Akme-Agon")
    os.makedirs(path, exist_ok=True)
    return path


def main():
    server.BASE = resource_dir()
    server.DB = os.path.join(data_dir(), "estudo.db")

    # Primeira abertura: se existir um estudo.db ao lado do programa
    # (da versão antiga com o iniciar.bat), ele é importado automaticamente.
    antigo = os.path.join(exe_dir(), "estudo.db")
    if not os.path.exists(server.DB) and os.path.exists(antigo):
        shutil.copy2(antigo, server.DB)

    server.init()
    httpd = ThreadingHTTPServer(("127.0.0.1", 0), server.Handler)  # porta livre
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    url = f"http://127.0.0.1:{httpd.server_address[1]}/"

    webview.create_window("Akme-Agon", url, width=1100, height=820, min_size=(420, 600))
    webview.start()  # bloqueia até a janela ser fechada
    httpd.shutdown()


if __name__ == "__main__":
    main()
