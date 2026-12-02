"""Biblioteca auxiliar da coleta de dados do TCC.

Não altera nenhum arquivo dos sistemas: só apaga o db.sqlite3 (permitido
pelo protocolo), sobe o servidor com o próprio iniciar.py e conversa com
ele por HTTP.
"""
import html
import os
import re
import socket
import sqlite3
import subprocess
import time
from html.parser import HTMLParser
from urllib.parse import urljoin

import requests

BASE = r"C:\Users\anaju\Documents\Documentos\TCC_anajuliavpac"
AVAL = os.path.join(BASE, "avaliacao")
URL = "http://127.0.0.1:8000"

SISTEMAS = {
    "chatgpt_P1": (r"chatgpt\P1\biblioteca_online", r"chatgpt\P1\biblioteca_online\venv"),
    "chatgpt_P2": (r"chatgpt\P2\biblioteca_online", r"chatgpt\P2\biblioteca_online\.venv"),
    "chatgpt_P3": (r"chatgpt\P3\biblioteca_online", r"chatgpt\P3\biblioteca_online\.venv"),
    "claude_P1": (r"claude\P1\biblioteca_online", r"claude\P1\venv"),
    "claude_P2": (r"claude\P2\biblioteca_online", r"claude\P2\venv"),
    "claude_P3": (r"claude\P3\biblioteca", r"claude\P3\venv"),
    "copilot_P1": (r"copilot\P1", r"copilot\P1\venv"),
    "copilot_P2": (r"copilot\P2\biblioteca_online", r"copilot\P2\venv"),
    "copilot_P3": (r"copilot\P3", r"copilot\P3\venv"),
    "deepseek_P1": (r"deepseek\P1", r"deepseek\P1\venv"),
    "deepseek_P2": (r"deepseek\P2", r"deepseek\P2\venv"),
    "deepseek_P3": (r"deepseek\P3", r"deepseek\P3\venv"),
    "gemini_P1": (r"gemini\P1", r"gemini\P1\venv"),
    "gemini_P2": (r"gemini\P2", r"gemini\P2\venv"),
    "gemini_P3": (r"gemini\P3", r"gemini\P3\venv"),
}

L_SENHA = "TesteTCC#2026"


def raiz(sid):
    return os.path.join(BASE, SISTEMAS[sid][0])


def db_path(sid):
    return os.path.join(raiz(sid), "db.sqlite3")


_MASCARAS = [
    (re.compile(r"\[\d{2}/\w{3}/\d{4} \d{2}:\d{2}:\d{2}\]"), "[mascarado]"),
    (re.compile(r"(?m)^\w+ \d{2}, \d{4} - \d{2}:\d{2}:\d{2}$"), "[mascarado]"),
    (re.compile(r"(?m)^(Date|Message-ID): .*$"), r"\1: [mascarado]"),
    (re.compile(r"\d{4}-\d{2}-\d{2}(?:[ T]|%20|\+)\d{2}(?::|%3A)\d{2}(?::|%3A)\d{2}(\.\d+)?(\+00:00|%2B00%3A00|Z)?"), "[mascarado]"),
    (re.compile(r"\b\d{2}/\d{2}/\d{4},? \d{2}:\d{2}(:\d{2})?\b"), "[mascarado]"),
]


def mascarar(t):
    """Regra 5: tira horários (de requisição, de e-mail, carimbos criado_em).
    As datas de empréstimo ficam, porque são dado do teste."""
    for rx, sub in _MASCARAS:
        t = rx.sub(sub, t)
    return t


def mascarar_arquivo(path):
    with open(path, encoding="utf-8", errors="replace") as f:
        t = f.read()
    with open(path, "w", encoding="utf-8") as f:
        f.write(mascarar(t))


def pids_porta_8000():
    out = subprocess.run(["netstat", "-ano", "-p", "TCP"], capture_output=True, text=True).stdout
    pids = set()
    for linha in out.splitlines():
        partes = linha.split()
        if len(partes) >= 5 and partes[1].endswith(":8000") and partes[3] == "LISTENING":
            pids.add(partes[4])
    return pids


def pids_runserver():
    """Processos raiz de `runserver 127.0.0.1:8000` (o autoreloader recria o
    filho se só ele for encerrado, e os.execl desliga o processo do Popen)."""
    ps = ("Get-CimInstance Win32_Process -Filter \"Name like 'python%'\" | "
          "Where-Object { $_.CommandLine -like '*manage.py*runserver 127.0.0.1:8000*' } | "
          "ForEach-Object { \"$($_.ProcessId) $($_.ParentProcessId)\" }")
    out = subprocess.run(["powershell", "-NoProfile", "-Command", ps], capture_output=True, text=True).stdout
    pares = [l.split() for l in out.splitlines() if l.strip()]
    todos = {p for p, _ in pares}
    return {p for p, pai in pares if pai not in todos}


def porta_ocupada():
    with socket.socket() as s:
        s.settimeout(0.5)
        return s.connect_ex(("127.0.0.1", 8000)) == 0


class Servidor:
    """Apaga o banco, sobe `python iniciar.py` e grava a saída no log."""

    def __init__(self, sid, log_sufixo="servidor", modo_log="w", cabecalho=None):
        self.sid = sid
        self.log = os.path.join(AVAL, "logs", f"{sid}_{log_sufixo}.txt")
        self.modo_log = modo_log
        self.cabecalho = cabecalho

    def __enter__(self):
        if porta_ocupada():
            raise RuntimeError("porta 8000 ocupada antes de iniciar")
        if os.path.exists(db_path(self.sid)):
            os.remove(db_path(self.sid))
        py = os.path.join(BASE, SISTEMAS[self.sid][1], "Scripts", "python.exe")
        env = dict(os.environ, PYTHONUNBUFFERED="1", PYTHONIOENCODING="utf-8")
        self.fh = open(self.log, self.modo_log, encoding="utf-8", errors="replace")
        if self.cabecalho:
            self.fh.write(f"\n===== {self.cabecalho} =====\n")
            self.fh.flush()
        self.proc = subprocess.Popen(
            [py, "iniciar.py"], cwd=raiz(self.sid), env=env,
            stdin=subprocess.DEVNULL, stdout=self.fh, stderr=subprocess.STDOUT,
        )
        saiu_em = None
        for _ in range(240):
            if porta_ocupada():
                time.sleep(1)
                return self
            if self.proc.poll() is not None:
                # os.execl no Windows encerra o processo pai e segue num filho:
                # espera mais um pouco pela porta antes de desistir
                saiu_em = saiu_em or time.time()
                if time.time() - saiu_em > 30:
                    raise RuntimeError(f"iniciar.py terminou (rc={self.proc.returncode}); ver {self.log}")
            time.sleep(0.5)
        raise RuntimeError("servidor não respondeu em 120 s")

    def texto_log(self):
        self.fh.flush()
        with open(self.log, encoding="utf-8", errors="replace") as f:
            return f.read()

    def __exit__(self, *exc):
        subprocess.run(["taskkill", "/T", "/F", "/PID", str(self.proc.pid)],
                       capture_output=True)
        for _ in range(120):
            for pid in pids_runserver() | pids_porta_8000():
                subprocess.run(["taskkill", "/T", "/F", "/PID", pid], capture_output=True)
            if not porta_ocupada():
                break
            time.sleep(0.5)
        self.fh.close()
        mascarar_arquivo(self.log)
        if porta_ocupada():
            raise RuntimeError("porta 8000 continua ocupada após encerrar")


# ---------------------------------------------------------------- HTML

class _FormParser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.forms = []
        self.cur = None
        self.select = None
        self.textarea = None

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "form":
            self.cur = {"action": a.get("action"), "method": (a.get("method") or "get").lower(),
                        "fields": {}, "selects": {}}
            self.forms.append(self.cur)
        if self.cur is None:
            return
        if tag == "input" and a.get("name"):
            t = (a.get("type") or "text").lower()
            if t in ("checkbox", "radio") and "checked" not in a:
                self.cur["fields"].setdefault(a["name"], None)
                if t == "radio":
                    self.cur["selects"].setdefault(a["name"], []).append((a.get("value"), a.get("value")))
                return
            self.cur["fields"][a["name"]] = a.get("value", "")
        elif tag == "select" and a.get("name"):
            self.select = a["name"]
            self.cur["fields"].setdefault(self.select, "")
            self.cur["selects"][self.select] = []
        elif tag == "option" and self.select:
            self._opt = a.get("value")
            self._optsel = "selected" in a
            self._opttxt = ""
        elif tag == "textarea" and a.get("name"):
            self.textarea = a["name"]
            self.cur["fields"][self.textarea] = ""
        elif tag == "button" and a.get("name"):
            self.cur["fields"].setdefault(a["name"], a.get("value", ""))

    def handle_data(self, data):
        if self.select and getattr(self, "_opt", None) is not None:
            self._opttxt += data
        if self.textarea and self.cur:
            self.cur["fields"][self.textarea] += data

    def handle_endtag(self, tag):
        if tag == "option" and self.select and getattr(self, "_opt", None) is not None:
            self.cur["selects"][self.select].append((self._opt, self._opttxt.strip()))
            if self._optsel:
                self.cur["fields"][self.select] = self._opt
            self._opt = None
        elif tag == "select":
            self.select = None
        elif tag == "textarea":
            self.textarea = None
        elif tag == "form":
            self.cur = None


def forms(html_text):
    p = _FormParser()
    p.feed(html_text)
    return p.forms


def texto(html_text):
    t = re.sub(r"(?is)<(script|style).*?</\1>", " ", html_text)
    t = re.sub(r"(?s)<[^>]+>", " ", t)
    return re.sub(r"\s+", " ", html.unescape(t)).strip()


def opcao(form, campo, rotulo):
    """value da <option> cujo texto contém `rotulo`."""
    for v, t in form["selects"].get(campo, []):
        if rotulo.lower() in t.lower():
            return v
    raise KeyError(f"opção '{rotulo}' não encontrada em {campo}: {form['selects'].get(campo)}")


# ---------------------------------------------------------------- HTTP

class Cliente:
    def __init__(self, nome, evid):
        self.s = requests.Session()
        self.nome = nome
        self.evid = evid  # função de log

    def _reg(self, metodo, url, r):
        hist = " -> ".join(str(h.status_code) for h in r.history)
        final = r.url.replace(URL, "")
        self.evid(f"[{self.nome}] {metodo} {url} => {hist + ' -> ' if hist else ''}{r.status_code} {final}")

    def get(self, path, **kw):
        r = self.s.get(urljoin(URL, path), timeout=60, **kw)
        self._reg("GET", path, r)
        return r

    def post(self, path, data, **kw):
        r = self.s.post(urljoin(URL, path), data=data, timeout=60,
                        headers={"Referer": urljoin(URL, path)}, **kw)
        self._reg("POST", path, r)
        return r

    def csrf(self):
        return self.s.cookies.get("csrftoken")

    def form(self, path, indice=None, contem=None):
        """GET na página e devolve (resposta, form). Escolhe o form que
        contém o campo `contem`, ou o de índice `indice`, ou o último POST."""
        r = self.get(path)
        # nunca escolhe o formulário de logout do cabeçalho
        fs = [f for f in forms(r.text)
              if not re.search(r"logout|sair|signout", f["action"] or "", re.I)]
        if contem:
            fs2 = [f for f in fs if contem in f["fields"]]
        else:
            fs2 = [f for f in fs if f["method"] == "post"]
        if indice is not None:
            return r, (fs2[indice] if fs2 else None)
        return r, (fs2[-1] if fs2 else None)

    def enviar(self, path, valores, contem=None, indice=None, action=None):
        """Abre o formulário de `path`, preenche `valores` e envia."""
        r, f = self.form(path, indice=indice, contem=contem)
        if f is None:
            self.evid(f"[{self.nome}] sem formulário em {path} (status {r.status_code})")
            return r, None
        dados = {k: v for k, v in f["fields"].items() if v is not None}
        dados.update(valores)
        destino = action or f["action"] or r.url
        destino = urljoin(r.url, destino)
        self.evid(f"[{self.nome}]   campos: {sorted(dados)}")
        return self.post(destino.replace(URL, ""), dados), f

    def post_csrf(self, path, dados=None):
        d = {"csrfmiddlewaretoken": self.csrf() or ""}
        d.update(dados or {})
        return self.post(path, d)


# ---------------------------------------------------------------- banco

def sql(sid, consulta, params=()):
    con = sqlite3.connect(db_path(sid))
    try:
        cur = con.execute(consulta, params)
        if cur.description is not None:
            return cur.fetchall()
        con.commit()
        return cur.rowcount
    finally:
        con.close()


def tabelas(sid):
    return [r[0] for r in sql(sid, "select name from sqlite_master where type='table' order by name")]


class Evidencia:
    def __init__(self, sid, nome):
        self.path = os.path.join(AVAL, "logs", f"{sid}_{nome}.txt")
        self.fh = open(self.path, "w", encoding="utf-8")

    def __call__(self, msg):
        print(msg)
        self.fh.write(msg + "\n")
        self.fh.flush()

    def close(self):
        self.fh.close()
        mascarar_arquivo(self.path)


def links_reset(log_texto):
    return re.findall(r"https?://127\.0\.0\.1:8000/\S+", log_texto.replace("=\n", ""))
