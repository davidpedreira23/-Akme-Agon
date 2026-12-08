"""Akme-Agon: aplicativo de desktop (janela própria + banco SQLite local).

Windows: abre numa janela própria (WebView2).
Linux:   abre numa janela própria se houver GTK/WebKit (pywebview);
         se não houver, abre no navegador padrão. Nada mais para instalar.
Wine:    o WebView2 não existe no Wine, então abre no navegador do Linux.

Variável opcional:  AKME_MODO=navegador  força o modo navegador.
Os dados ficam em %APPDATA%\\Akme-Agon (Windows) ou ~/.local/share/Akme-Agon (Linux).
"""
import os
import shutil
import sys
import threading
import time
import webbrowser
from http.server import ThreadingHTTPServer

import server

VERSAO = "0.2.0-beta"
SAIR_APOS = 12  # segundos sem a página voltar depois de fechada (modo navegador)


def resource_dir():
    # pasta onde o index.html está (dentro do .exe ou ao lado do script)
    return getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))


def exe_dir():
    if getattr(sys, "frozen", False):
        return os.path.dirname(sys.executable)
    return os.path.dirname(os.path.abspath(__file__))


def data_dir():
    root = os.environ.get("APPDATA")  # Windows (e Wine)
    if not root:
        root = os.environ.get("XDG_DATA_HOME") or os.path.join(
            os.path.expanduser("~"), ".local", "share")
    path = os.path.join(root, "Akme-Agon")
    os.makedirs(path, exist_ok=True)
    return path


def is_wine():
    try:
        import ctypes
        ctypes.windll.ntdll.wine_get_version  # só existe dentro do Wine
        return True
    except Exception:
        return False


def main():
    if "--versao" in sys.argv:  # usado pelo instalador para testar se o programa roda
        print(f"Akme-Agon {VERSAO}")
        return
    server.BASE = resource_dir()
    server.DB = os.path.join(data_dir(), "estudo.db")

    # Primeira abertura: se existir um estudo.db ao lado do programa
    # (da versão antiga com o iniciar.bat), ele é importado automaticamente.
    antigo = os.path.join(exe_dir(), "estudo.db")
    if not os.path.exists(server.DB) and os.path.exists(antigo):
        shutil.copy2(antigo, server.DB)

    server.init()

    navegador = os.environ.get("AKME_MODO") == "navegador" or is_wine()
    webview = None
    if not navegador:
        if sys.platform.startswith("linux"):
            # evita janela em branco do WebKitGTK em alguns drivers (ex.: NVIDIA)
            os.environ.setdefault("WEBKIT_DISABLE_DMABUF_RENDERER", "1")
        try:
            import webview
        except Exception:
            navegador = True

    # no modo navegador usa porta fixa, para dar para abrir o endereço à mão
    try:
        httpd = ThreadingHTTPServer(("127.0.0.1", 8765 if navegador else 0), server.Handler)
    except OSError:
        httpd = ThreadingHTTPServer(("127.0.0.1", 0), server.Handler)
    url = f"http://127.0.0.1:{httpd.server_address[1]}/"
    threading.Thread(target=httpd.serve_forever, daemon=True).start()

    if not navegador:
        try:
            webview.create_window("Akme-Agon", url, width=1100, height=820, min_size=(420, 600))
            webview.start()  # bloqueia até a janela ser fechada
            httpd.shutdown()
            return
        except Exception:
            navegador = True  # sem GTK/Qt: usa o navegador

    print(f"Akme-Agon aberto no navegador: {url}")
    print("Ele encerra sozinho ao fechar a aba (ou aperte Ctrl+C neste terminal).")
    try:
        webbrowser.open(url)
    except Exception:
        pass
    try:
        while True:
            time.sleep(1)
            bye = server.HB["bye"]
            if bye and server.HB["ping"] < bye and time.time() - bye > SAIR_APOS:
                break  # a aba foi fechada e não voltou (recarregar não conta)
    except KeyboardInterrupt:
        pass
    httpd.shutdown()


if __name__ == "__main__":
    main()
