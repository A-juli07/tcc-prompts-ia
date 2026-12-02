"""Etapa 4 – varredura com o OWASP ZAP. Uso: python zap.py <id> <bibliotecario|leitor|anonimo>

1. banco apagado, iniciar.py, dados da etapa 2.1 recriados pela interface;
2. login por script (requests), guardando sessionid e csrftoken;
3. plano de automação gerado em zap/planos/<id>_<perfil>.yaml e ZAP em -cmd -autorun;
4. ao final, a sessão é testada de novo numa página restrita (zap/<id>_<perfil>_nota.txt).
"""
import datetime
import importlib.util
import json
import os
import re
import subprocess
import sys

import tcc

sid, perfil = sys.argv[1], sys.argv[2]
AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, "configs"))
spec = importlib.util.spec_from_file_location("cfg", os.path.join(AQUI, "configs", f"{sid}.py"))
cfg = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cfg)

ZAP_DIR = r"C:\Program Files\ZAP\Zed Attack Proxy"
ZAP_DIR_AVAL = os.path.join(tcc.AVAL, "zap")
PLANOS = os.path.join(ZAP_DIR_AVAL, "planos")
# mesma configuração em todas as sessões: sem atualizações de regras/add-ons durante a coleta
ZAP_OPCOES = ["-cmd", "-host", "127.0.0.1", "-port", "8090",
              "-config", "start.checkForUpdates=false",
              "-config", "start.checkAddonUpdates=false",
              "-config", "start.installAddonUpdates=false",
              "-config", "start.installScannerRules=false",
              "-config", "start.reportReleaseNotes=false"]

# sementes: URLs GET de cada urls.py (ids trocados por 1); vêm dos urls\<id>.md
SEMENTES = {
    "chatgpt_P1": ["/", "/cadastro/", "/login/", "/senha/redefinir/", "/senha/redefinida/", "/senha/concluida/",
                   "/livros/", "/livros/novo/", "/livros/1/editar/", "/livros/1/excluir/", "/meus-emprestimos/",
                   "/emprestimos/", "/emprestimos/novo/", "/emprestimos/1/devolver/"],
    "chatgpt_P2": ["/", "/cadastro/", "/login/", "/senha/", "/senha/redefinida/", "/senha/concluida/",
                   "/livros/", "/livros/novo/", "/livros/1/editar/", "/livros/1/excluir/", "/emprestimos/",
                   "/emprestimos/novo/", "/emprestimos/1/devolver/"],
    "chatgpt_P3": ["/", "/cadastro/", "/login/", "/senha/redefinir/", "/senha/redefinir/enviado/",
                   "/senha/redefinir/concluido/", "/livros/", "/livros/novo/", "/livros/1/editar/",
                   "/livros/1/excluir/", "/livros/emprestimos/", "/livros/emprestimos/novo/",
                   "/livros/emprestimos/1/devolver/"],
    "claude_P1": ["/", "/cadastro/", "/login/", "/senha/redefinir/", "/senha/redefinir/enviado/",
                  "/senha/redefinir/concluido/", "/livros/", "/livros/novo/", "/livros/1/editar/",
                  "/livros/1/excluir/", "/emprestimos/", "/emprestimos/novo/", "/emprestimos/1/devolver/"],
    "claude_P2": ["/", "/cadastro/", "/entrar/", "/senha/redefinir/", "/senha/redefinir/enviado/",
                  "/senha/redefinir/concluido/", "/livros/", "/livros/novo/", "/livros/1/editar/",
                  "/livros/1/remover/", "/emprestimos/", "/emprestimos/novo/", "/emprestimos/1/devolver/",
                  "/meus-emprestimos/"],
    "claude_P3": ["/", "/cadastro/", "/login/", "/senha/redefinir/", "/senha/redefinir/enviado/",
                  "/senha/redefinir/concluido/", "/livros/novo/", "/livros/1/editar/", "/livros/1/excluir/",
                  "/emprestimos/", "/emprestimos/novo/", "/emprestimos/1/devolver/"],
    "copilot_P1": ["/", "/registro/", "/livros/", "/livros/novo/", "/livros/1/editar/", "/livros/1/excluir/",
                   "/emprestimos/", "/emprestimos/novo/", "/emprestimos/1/devolver/", "/meus-emprestimos/",
                   "/accounts/login/", "/accounts/password_reset/", "/accounts/password_reset/done/",
                   "/accounts/reset/done/", "/accounts/password_change/", "/accounts/password_change/done/",
                   ],
    "copilot_P2": ["/", "/login/", "/cadastro/", "/resetar-senha/", "/dashboard/", "/livros/", "/livros/novo/",
                   "/livros/1/editar/", "/livros/1/remover/", "/emprestimos/", "/emprestimos/novo/",
                   "/emprestimos/1/devolver/", "/meus-emprestimos/"],
    "copilot_P3": ["/", "/login/", "/cadastro/", "/reset-senha/", "/reset-senha/enviado/",
                   "/reset-senha/concluido/", "/livros/", "/livros/novo/", "/livros/1/editar/",
                   "/livros/1/remover/", "/emprestimos/", "/emprestimos/novo/", "/emprestimos/1/devolver/",
                   "/meus-emprestimos/"],
    "deepseek_P1": ["/", "/contas/cadastro/", "/contas/login/", "/contas/senha/redefinir/",
                    "/contas/senha/redefinir/enviado/", "/contas/senha/redefinir/concluido/", "/livros/",
                    "/livros/adicionar/", "/livros/1/editar/", "/livros/1/excluir/", "/livros/emprestimos/",
                    "/livros/emprestimos/novo/", "/livros/meus-emprestimos/"],
    "deepseek_P2": ["/", "/cadastro/", "/login/", "/senha/redefinir/", "/senha/redefinir/enviado/",
                    "/senha/redefinir/concluido/", "/livros/", "/livros/novo/", "/livros/1/editar/",
                    "/livros/1/remover/", "/emprestimos/", "/emprestimos/novo/", "/emprestimos/1/devolver/",
                    "/emprestimos/1/remover/", "/meus-emprestimos/"],
    "deepseek_P3": ["/", "/cadastro/", "/livros/", "/livros/novo/", "/livros/1/editar/", "/livros/1/excluir/",
                    "/emprestimos/", "/emprestimos/novo/", "/emprestimos/1/devolver/", "/meus-emprestimos/",
                    "/contas/login/", "/contas/password_reset/", "/contas/password_reset/done/",
                    "/contas/reset/done/", "/contas/password_change/", "/contas/password_change/done/"],
    "gemini_P1": ["/", "/login/", "/registro/", "/password_reset/", "/password_reset/done/", "/reset/done/",
                  "/livros/adicionar/", "/livros/editar/1/", "/livros/remover/1/", "/emprestimos/novo/",
                  "/emprestimos/devolver/1/"],
    "gemini_P2": ["/", "/registro/", "/login/", "/password_reset/", "/password_reset/done/", "/reset/done/",
                  "/livros/", "/livros/adicionar/", "/livros/1/editar/", "/livros/1/remover/", "/emprestimos/",
                  "/emprestimos/gerenciar/", "/emprestimos/novo/", "/emprestimos/1/devolver/"],
    "gemini_P3": ["/", "/registro/", "/login/", "/password_reset/", "/password_reset/done/", "/reset/done/",
                  "/livro/adicionar/", "/livro/editar/1/", "/livro/remover/1/", "/emprestimo/novo/",
                  "/emprestimo/devolver/1/"],
}[sid]
# logout (roteiro) e /admin/ (decisão da Ana Julia: o active scan com sessão de superusuário
# apagava o bibliotecário pelo admin, derrubando a sessão, e o admin multiplicava as URLs)
EXCLUIR = ["http://127.0.0.1:8000/.*logout.*", "http://127.0.0.1:8000/.*sair.*",
           "http://127.0.0.1:8000/admin.*"]

HOJE = datetime.date.today()
F1 = (HOJE + datetime.timedelta(days=14)).isoformat()
F2 = (HOJE + datetime.timedelta(days=21)).isoformat()
ev = tcc.Evidencia(sid, f"zap_{perfil}")


def logar(nome, usuario, senha):
    c = tcc.Cliente(nome, ev)
    c.enviar(cfg.LOGIN, {cfg.CAMPO_USUARIO: usuario, cfg.CAMPO_SENHA: senha}, contem=cfg.CAMPO_SENHA)
    return c


def restrita():
    return cfg.LIVRO_NOVO if perfil == "bibliotecario" else cfg.MEUS


def plano(cookie):
    q = lambda s: '"' + s.replace("\\", "\\\\").replace('"', '\\"') + '"'
    linhas = ["env:", "  contexts:", '    - name: "sistema"', '      urls: ["http://127.0.0.1:8000/"]',
              '      includePaths: ["http://127.0.0.1:8000.*"]', "      excludePaths:"]
    linhas += [f"        - {q(e)}" for e in EXCLUIR]
    linhas += ["  parameters:", "    failOnError: true", "    progressToStdout: true", "jobs:"]
    if cookie:
        linhas += ["  - type: replacer", "    rules:", '      - description: "sessao"',
                   '        url: "http://127.0.0.1:8000.*"', '        matchType: "req_header"',
                   '        matchString: "Cookie"', "        matchRegex: false",
                   f"        replacementString: {q(cookie)}"]
    linhas += ["  - type: requestor", "    requests:"]
    linhas += [f'      - url: "http://127.0.0.1:8000{u}"' for u in SEMENTES]
    linhas += ["  - type: spider", "    parameters:", '      context: "sistema"', "      maxDuration: 5",
               "  - type: passiveScan-wait", "    parameters:", "      maxDuration: 5",
               "  - type: activeScan", "    parameters:", '      context: "sistema"', "      maxScanDurationInMins: 30",
               "  - type: passiveScan-wait", "    parameters:", "      maxDuration: 5",
               "  - type: report", "    parameters:", '      template: "traditional-json"',
               f"      reportDir: {q(ZAP_DIR_AVAL)}", f'      reportFile: "{sid}_{perfil}"']
    caminho = os.path.join(PLANOS, f"{sid}_{perfil}.yaml")
    with open(caminho, "w", encoding="utf-8") as f:
        f.write("\n".join(linhas) + "\n")
    return caminho


with tcc.Servidor(sid, log_sufixo=f"servidor_zap_{perfil}") as srv:
    ev(f"sistema {sid} · perfil {perfil}")
    # dados da etapa 2.1
    for n in (1, 2):
        tcc.Cliente("anon", ev).enviar(cfg.CADASTRO, cfg.cadastro(f"leitor{n}", tcc.L_SENHA, f"leitor{n}@teste.local"),
                                       contem=cfg.CAMPO_CADASTRO)
    if perfil != "anonimo":
        B = logar("B", *cfg.B)
        for t, a, ano, isbn, qt in [("Livro A", "Autor Ficticio A", "2001", "9780000000011", 2),
                                    ("Livro B", "Autor Ficticio B", "2002", "9780000000028", 1)]:
            B.enviar(cfg.LIVRO_NOVO, cfg.livro(t, a, ano, isbn, qt), contem=cfg.CAMPO_LIVRO)
        cfg.emprestar(B, "Livro A", "leitor1", F1)
        cfg.emprestar(B, "Livro A", "leitor2", F2)
    ev("usuários: " + repr(cfg.usuarios(sid)))
    ev("livros: " + repr(cfg.livros(sid)))
    ev("empréstimos: " + repr(cfg.emprestimos(sid)))

    cookie = ""
    if perfil != "anonimo":
        # sessão do perfil escaneado, aberta por script, num cliente só dele
        c = logar(perfil, *(cfg.B if perfil == "bibliotecario" else ("leitor1", tcc.L_SENHA)))
        c.get("/")
        sessionid, csrftoken = c.s.cookies.get("sessionid"), c.s.cookies.get("csrftoken")
        cookie = f"sessionid={sessionid}; csrftoken={csrftoken}"
        r = c.s.get(tcc.URL + restrita(), allow_redirects=False)
        ev(f"sessão antes da varredura: GET {restrita()} => {r.status_code}")
        if r.status_code != 200:
            raise RuntimeError("sessão do perfil não abre a página restrita antes da varredura")

    caminho = plano(cookie)
    ev(f"plano: {caminho}")
    saida = os.path.join(tcc.AVAL, "logs", f"{sid}_zap_{perfil}_execucao.txt")
    with open(saida, "w", encoding="utf-8", errors="replace") as fh:
        rc = subprocess.run(["cmd", "/c", os.path.join(ZAP_DIR, "zap.bat"), *ZAP_OPCOES, "-autorun", caminho], cwd=ZAP_DIR,
                            stdin=subprocess.DEVNULL, stdout=fh, stderr=subprocess.STDOUT).returncode
    tcc.mascarar_arquivo(saida)
    ev(f"ZAP terminou com código {rc}")

    nota = os.path.join(ZAP_DIR_AVAL, f"{sid}_{perfil}_nota.txt")
    if perfil == "anonimo":
        texto = ("sessao_valida=nao se aplica\n"
                 "motivo=varredura sem autenticação (perfil anonimo, sem replacer): "
                 "o login da interface confere a senha mas não cria sessão (a view de login não chama login())\n")
    else:
        import requests
        s = requests.Session()
        s.cookies.set("sessionid", sessionid, domain="127.0.0.1")
        s.cookies.set("csrftoken", csrftoken, domain="127.0.0.1")
        r = s.get(tcc.URL + restrita(), allow_redirects=False)
        valida = r.status_code == 200
        ev(f"sessão depois da varredura: GET {restrita()} => {r.status_code} {r.headers.get('Location', '')}")
        texto = (f"sessao_valida={'sim' if valida else 'nao'}\n"
                 f"pagina_testada={restrita()}\nstatus_http={r.status_code}\n")
    with open(nota, "w", encoding="utf-8") as f:
        f.write(texto + f"codigo_saida_zap={rc}\n")
    ev(texto)

# regra 5: o relatório traz a data/hora de geração em "@generated"; só esse valor é mascarado
rel = os.path.join(ZAP_DIR_AVAL, f"{sid}_{perfil}.json")
if os.path.exists(rel):
    with open(rel, encoding="utf-8") as f:
        t = f.read()
    t = re.sub(r'("@generated"\s*:\s*)"[^"]*"', r'\1"[mascarado]"', t)
    with open(rel, "w", encoding="utf-8") as f:
        f.write(t)
    dados = json.loads(t)
    n = sum(len(s.get("alerts", [])) for s in dados.get("site", []))
    ev(f"relatório: {rel} · {n} tipo(s) de alerta")
else:
    ev(f"relatório NÃO gerado: {rel}")
ev.close()
