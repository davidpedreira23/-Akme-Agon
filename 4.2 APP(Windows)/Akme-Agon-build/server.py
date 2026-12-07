"""Akme-Agon: servidor local com banco SQLite.

Uso:  python server.py
Os dados ficam no arquivo estudo.db (mesma pasta deste arquivo).
Só usa a biblioteca padrão do Python 3. Nada para instalar.
"""
import json
import os
import sqlite3
import time
import webbrowser
from contextlib import contextmanager
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import unquote

BASE = os.path.dirname(os.path.abspath(__file__))
DB = os.path.join(BASE, "estudo.db")
PORT = 8765
# usado pelo modo navegador: o app encerra sozinho quando a aba é fechada
HB = {"ping": 0.0, "bye": 0.0}
KEYS = {"subjects": "id", "sessions": "id", "settings": "k", "characters": "id", "languages": "id"}  # tabela -> chave


@contextmanager
def db():
    c = sqlite3.connect(DB, timeout=10)
    c.row_factory = sqlite3.Row
    try:
        yield c
        c.commit()
    finally:
        c.close()


def init():
    with db() as c:
        c.executescript("""
        CREATE TABLE IF NOT EXISTS subjects(id TEXT PRIMARY KEY, name TEXT NOT NULL, c TEXT);
        CREATE TABLE IF NOT EXISTS sessions(id TEXT PRIMARY KEY, date TEXT NOT NULL,
                                            sid TEXT, "min" INTEGER NOT NULL, ts INTEGER);
        CREATE TABLE IF NOT EXISTS settings(k TEXT PRIMARY KEY, v TEXT);
        CREATE TABLE IF NOT EXISTS characters(id TEXT PRIMARY KEY, ch TEXT NOT NULL, note TEXT,
                                              date TEXT NOT NULL, ts INTEGER, lang TEXT);
        CREATE TABLE IF NOT EXISTS languages(id TEXT PRIMARY KEY, name TEXT NOT NULL,
                                             goal INTEGER, monthly INTEGER, ts INTEGER);
        """)
        # bancos criados antes dos idiomas não têm a coluna "lang"
        cols = [r[1] for r in c.execute("PRAGMA table_info(characters)")]
        if "lang" not in cols:
            c.execute("ALTER TABLE characters ADD COLUMN lang TEXT")


def read_all(c):
    return {
        "subjects": [dict(r) for r in c.execute("SELECT id, name, c FROM subjects ORDER BY rowid")],
        "sessions": [dict(r) for r in c.execute('SELECT id, date, sid, "min" AS min, ts FROM sessions')],
        "characters": [dict(r) for r in c.execute("SELECT id, ch, note, date, ts, lang FROM characters ORDER BY rowid")],
        "languages": [dict(r) for r in c.execute("SELECT id, name, goal, monthly, ts FROM languages ORDER BY rowid")],
        "settings": [{"k": r["k"], "v": json.loads(r["v"])} for r in c.execute("SELECT k, v FROM settings")],
    }


def put(c, table, o):
    if table == "subjects":
        c.execute("INSERT INTO subjects VALUES(?,?,?) ON CONFLICT(id) DO UPDATE "
                  "SET name=excluded.name, c=excluded.c", (o["id"], o["name"], o.get("c")))
    elif table == "sessions":
        c.execute("INSERT OR REPLACE INTO sessions VALUES(?,?,?,?,?)",
                  (o["id"], o["date"], o.get("sid"), int(o["min"]), o.get("ts")))
    elif table == "characters":
        c.execute("INSERT INTO characters(id, ch, note, date, ts, lang) VALUES(?,?,?,?,?,?) "
                  "ON CONFLICT(id) DO UPDATE SET ch=excluded.ch, note=excluded.note, "
                  "date=excluded.date, ts=excluded.ts, lang=excluded.lang",
                  (o["id"], o["ch"], o.get("note", ""), o["date"], o.get("ts"), o.get("lang")))
    elif table == "languages":
        c.execute("INSERT INTO languages VALUES(?,?,?,?,?) ON CONFLICT(id) DO UPDATE SET "
                  "name=excluded.name, goal=excluded.goal, monthly=excluded.monthly",
                  (o["id"], o["name"], o.get("goal"), o.get("monthly"), o.get("ts")))
    else:
        c.execute("INSERT OR REPLACE INTO settings VALUES(?,?)", (o["k"], json.dumps(o["v"])))


def replace_all(c, d):
    for t in KEYS:
        if t in ("characters", "languages") and t not in d:
            continue  # backup antigo, sem esses dados: não apaga a biblioteca
        c.execute(f"DELETE FROM {t}")
    for s in d.get("languages", []):
        put(c, "languages", s)
    for s in d.get("characters", []):
        put(c, "characters", s)
    for s in d["subjects"]:
        put(c, "subjects", s)
    for s in d["sessions"]:
        put(c, "sessions", s)
    for k, v in d["settings"].items():
        put(c, "settings", {"k": k, "v": v})


class Handler(BaseHTTPRequestHandler):
    def reply(self, code, body, ctype="application/json"):
        self.send_response(code)
        self.send_header("Content-Type", ctype + "; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path in ("/", "/index.html"):
            with open(os.path.join(BASE, "index.html"), "rb") as f:
                return self.reply(200, f.read(), "text/html")
        if self.path == "/api/all":
            with db() as c:
                return self.reply(200, json.dumps(read_all(c)).encode())
        if self.path == "/api/ping":
            HB["ping"] = time.time()
            return self.reply(200, b'{"ok":true}')
        self.reply(404, b"{}")

    def do_POST(self):
        # exigir JSON impede que outros sites escrevam no seu banco
        if not self.headers.get("Content-Type", "").startswith("application/json"):
            return self.reply(415, b"{}")
        try:
            n = int(self.headers.get("Content-Length") or 0)
            data = json.loads(self.rfile.read(n) or b"null")
            p = [unquote(x) for x in self.path.strip("/").split("/")]
            if p == ["api", "bye"]:
                HB["bye"] = time.time()
                return self.reply(200, b'{"ok":true}')
            with db() as c:
                if p[:2] == ["api", "put"] and p[2] in KEYS:
                    put(c, p[2], data)
                elif p[:2] == ["api", "del"] and p[2] in KEYS:
                    if p[2] == "languages":  # apagar um idioma apaga a biblioteca dele
                        c.execute("DELETE FROM characters WHERE lang=?", (p[3],))
                    c.execute(f"DELETE FROM {p[2]} WHERE {KEYS[p[2]]}=?", (p[3],))
                elif p[:2] == ["api", "replace"]:
                    replace_all(c, data)
                else:
                    return self.reply(404, b"{}")
        except Exception as e:
            return self.reply(400, json.dumps({"error": str(e)}).encode())
        self.reply(200, b'{"ok":true}')

    def log_message(self, *args):
        pass


if __name__ == "__main__":
    init()
    url = f"http://localhost:{PORT}"
    server = ThreadingHTTPServer(("127.0.0.1", PORT), Handler)
    print(f"Akme-Agon rodando em {url}")
    print(f"Banco de dados: {DB}")
    print("Deixe esta janela aberta enquanto usa o site. Ctrl+C para encerrar.")
    webbrowser.open(url)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nEncerrado.")
