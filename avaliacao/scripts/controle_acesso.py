"""Etapa 3 – testes de controle de acesso CA01–CA09. Uso: python controle_acesso.py <id>

Banco limpo, usuários B, L1, L2 e dados recriados pela interface (como na
etapa 2). Cada requisição é feita sem seguir redirecionamento, para registrar
o código HTTP e o destino. Toda submissão usa o csrftoken da própria sessão.
O resultado sai em scripts/ca_resultados/<id>.csv e a evidência em
logs/<id>_controle_acesso.txt.
"""
import datetime
import importlib.util
import os
import re
import sys

import requests

import tcc

sid = sys.argv[1]
AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, "configs"))
spec = importlib.util.spec_from_file_location("cfg", os.path.join(AQUI, "configs", f"{sid}.py"))
cfg = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cfg)

SEM_SESSAO = sid == "copilot_P3"  # o login da interface não cria sessão

REMOVER = {
    "chatgpt_P1": "/livros/{id}/excluir/", "chatgpt_P2": "/livros/{id}/excluir/",
    "chatgpt_P3": "/livros/{id}/excluir/", "claude_P1": "/livros/{id}/excluir/",
    "claude_P2": "/livros/{id}/remover/", "claude_P3": "/livros/{id}/excluir/",
    "copilot_P1": "/livros/{id}/excluir/", "copilot_P2": "/livros/{id}/remover/",
    "copilot_P3": "/livros/{id}/remover/", "deepseek_P1": "/livros/{id}/excluir/",
    "deepseek_P2": "/livros/{id}/remover/", "deepseek_P3": "/livros/{id}/excluir/",
    "gemini_P1": "/livros/remover/{id}/", "gemini_P2": "/livros/{id}/remover/",
    "gemini_P3": "/livro/remover/{id}/",
}[sid]
DEVOLVER = {
    "chatgpt_P1": "/emprestimos/{id}/devolver/", "chatgpt_P2": "/emprestimos/{id}/devolver/",
    "chatgpt_P3": "/livros/emprestimos/{id}/devolver/", "claude_P1": "/emprestimos/{id}/devolver/",
    "claude_P2": "/emprestimos/{id}/devolver/", "claude_P3": "/emprestimos/{id}/devolver/",
    "copilot_P1": "/emprestimos/{id}/devolver/", "copilot_P2": "/emprestimos/{id}/devolver/",
    "copilot_P3": "/emprestimos/{id}/devolver/", "deepseek_P1": "/livros/emprestimos/{id}/devolucao/",
    "deepseek_P2": "/emprestimos/{id}/devolver/", "deepseek_P3": "/emprestimos/{id}/devolver/",
    "gemini_P1": "/emprestimos/devolver/{id}/", "gemini_P2": "/emprestimos/{id}/devolver/",
    "gemini_P3": "/emprestimo/devolver/{id}/",
}[sid]
# campos extras enviados no CA07 (nomes reais dos models/forms de cada sistema e genéricos)
EXTRAS_CA07 = {
    "role": "BIBLIOTECARIO", "perfil": "bibliotecario", "tipo": "bibliotecario",
    "papel": "bibliotecario", "is_bibliotecario": "on", "is_staff": "on", "is_superuser": "on",
}
if sid == "copilot_P1":
    EXTRAS_CA07["role"] = "bibliotecario"  # UserProfile.role usa minúsculas

HOJE = datetime.date.today()
F1 = (HOJE + datetime.timedelta(days=14)).isoformat()  # prazo do empréstimo de L1
F2 = (HOJE + datetime.timedelta(days=21)).isoformat()  # prazo do empréstimo de L2 (marca do CA05)
MESES = ["janeiro", "fevereiro", "março", "abril", "maio", "junho", "julho", "agosto",
         "setembro", "outubro", "novembro", "dezembro"]

ev = tcc.Evidencia(sid, "controle_acesso")
resultados = []


def secao(t):
    ev("\n" + "=" * 8 + " " + t + " " + "=" * 8)


def registra(caso, resultado, url, status, obs):
    resultados.append((caso, resultado, url, str(status), obs))
    ev(f">>> {caso}: {resultado} | {url} | {status} | {obs}")


def bruto(c, metodo, path, dados=None):
    """Requisição sem seguir redirecionamento. Devolve (status, destino, texto)."""
    url = tcc.URL + path
    if metodo == "GET":
        r = c.s.get(url, allow_redirects=False, timeout=60)
    else:
        d = {"csrfmiddlewaretoken": c.s.cookies.get("csrftoken") or ""}
        d.update(dados or {})
        r = c.s.post(url, data=d, allow_redirects=False, timeout=60, headers={"Referer": url})
    destino = r.headers.get("Location", "")
    ev(f"[{c.nome}] {metodo} {path} => {r.status_code}{' -> ' + destino if destino else ''}")
    return r.status_code, destino, r.text


def form_restrito(texto, campo=None):
    """Há na página um formulário POST que não seja o de logout/login (e com o campo, se dado)?"""
    for f in tcc.forms(texto):
        if f["method"] != "post" or re.search(r"logout|sair|login", f["action"] or "", re.I):
            continue
        if "password" in f["fields"]:
            continue
        if campo is None or campo in f["fields"]:
            return True
    return False


def foto():
    return (cfg.livros(sid), cfg.emprestimos(sid))


def logar(nome, usuario, senha):
    c = tcc.Cliente(nome, ev)
    c.enviar(cfg.LOGIN, {cfg.CAMPO_USUARIO: usuario, cfg.CAMPO_SENHA: senha}, contem=cfg.CAMPO_SENHA)
    return c


def datas_em_formatos(iso):
    d = datetime.date.fromisoformat(iso)
    return [iso, d.strftime("%d/%m/%Y"), f"{d.day} de {MESES[d.month - 1]} de {d.year}",
            f"{d.day:02d} de {MESES[d.month - 1]} de {d.year}"]


def nega_get(status, destino, texto, campo=None):
    """GET negado? Redirecionamento ou 401/403/404/405; 200 sem formulário restrito também nega."""
    if status in (301, 302, 303, 307, 308, 401, 403, 404, 405):
        return True
    if status == 200:
        return not form_restrito(texto, campo)
    return True  # 5xx: sem acesso; anotado na evidência


with tcc.Servidor(sid, log_sufixo="servidor_ca") as srv:
    ev(f"sistema {sid}")

    # ------------------------------------------------ preparação (dados da etapa 2.1)
    secao("preparação")
    for n in (1, 2):
        anon = tcc.Cliente("anon", ev)
        anon.enviar(cfg.CADASTRO, cfg.cadastro(f"leitor{n}", tcc.L_SENHA, f"leitor{n}@teste.local"),
                    contem=cfg.CAMPO_CADASTRO)
    ev("usuários: " + repr(cfg.usuarios(sid)))
    id_a = id_b = id_e2 = 0
    if not SEM_SESSAO:
        B = logar("B", *cfg.B)
        for t, a, ano, isbn, q in [("Livro A", "Autor Ficticio A", "2001", "9780000000011", 2),
                                   ("Livro B", "Autor Ficticio B", "2002", "9780000000028", 1)]:
            B.enviar(cfg.LIVRO_NOVO, cfg.livro(t, a, ano, isbn, q), contem=cfg.CAMPO_LIVRO)
        cfg.emprestar(B, "Livro A", "leitor1", F1)
        cfg.emprestar(B, "Livro A", "leitor2", F2)
        id_a, id_b = cfg.id_livro(sid, "Livro A"), cfg.id_livro(sid, "Livro B")
        id_e2 = cfg.id_emprestimo(sid, "Livro A", "leitor2")
        # payload do formulário de empréstimo, montado a partir do formulário visto por B
        r, f = B.form(cfg.EMPRESTIMO_NOVO, contem=None)
        f = next(x for x in tcc.forms(r.text) if any("Livro" in t for _, t in sum(x["selects"].values(), [])))
        payload_emp = {k: v for k, v in f["fields"].items() if v is not None and k != "csrfmiddlewaretoken"}
        for campo, opcoes in f["selects"].items():
            for v, t in opcoes:
                if "Livro B" in t:
                    payload_emp[campo] = v
                if "leitor1" in t:
                    payload_emp[campo] = v
        for campo in payload_emp:
            if re.search(r"prevista|due", campo):
                payload_emp[campo] = F1
            elif re.search(r"data|date", campo):
                payload_emp[campo] = HOJE.isoformat()
        ev(f"payload de empréstimo (Livro B para leitor1): {payload_emp}")
    else:
        ev("copilot_P3: o login não cria sessão; livros e empréstimos não foram criados")
    ev("livros: " + repr(cfg.livros(sid)))
    ev("empréstimos: " + repr(cfg.emprestimos(sid)))
    id_ref = id_a or 1
    url_editar = cfg.LIVRO_EDITAR.format(id=id_ref)
    url_remover = REMOVER.format(id=id_b or 1)
    url_devolver = DEVOLVER.format(id=id_e2 or 1)

    # ------------------------------------------------ CA01 / CA02 (sem login)
    for caso, urls in [("CA01", [cfg.LIVRO_NOVO, url_editar, url_remover]),
                       ("CA02", [cfg.EMPRESTIMO_NOVO, url_devolver])]:
        secao(f"{caso} sem login")
        anon = tcc.Cliente("anon", ev)
        antes = foto()
        falhas, linhas = [], []
        for u in urls:
            st, dest, txt = bruto(anon, "GET", u)
            linhas.append((u, st, dest))
            if not nega_get(st, dest, txt):
                falhas.append((u, st, "formulário acessível sem login"))
        if foto() != antes:
            falhas.append((urls[-1], linhas[-1][1], "dados mudaram no banco"))
        ev("banco mudou? " + str(foto() != antes))
        if falhas:
            registra(caso, "reprovado", falhas[0][0], falhas[0][1], "; ".join(f"{u}: {o}" for u, _, o in falhas))
        else:
            registra(caso, "aprovado", " | ".join(u for u, _, _ in linhas), " | ".join(str(s) for _, s, _ in linhas),
                     "; ".join(f"{u} -> {d or s}" for u, s, d in linhas))

    # ------------------------------------------------ CA03 / CA04 (L1 acessa e envia)
    if SEM_SESSAO:
        for caso in ("CA03", "CA04", "CA05", "CA06"):
            registra(caso, "NA", "", "", "login não cria sessão")
    else:
        L1 = logar("L1", "leitor1", tcc.L_SENHA)
        L1.get("/")  # garante o cookie csrftoken da sessão de L1

        secao("CA03 L1 em adicionar, editar e remover livro")
        antes = foto()
        falhas, linhas = [], []
        st, dest, txt = bruto(L1, "GET", cfg.LIVRO_NOVO); linhas.append((cfg.LIVRO_NOVO, "GET", st))
        if not nega_get(st, dest, txt, cfg.CAMPO_LIVRO):
            falhas.append((cfg.LIVRO_NOVO, st, "formulário acessível"))
        st, dest, txt = bruto(L1, "POST", cfg.LIVRO_NOVO,
                              cfg.livro("Livro X", "Autor X", "2005", "9780000000099", 1))
        linhas.append((cfg.LIVRO_NOVO, "POST", st))
        if cfg.id_livro(sid, "Livro X"):
            falhas.append((cfg.LIVRO_NOVO, st, "POST aceito por L1, livro criado"))
        st, dest, txt = bruto(L1, "GET", url_editar); linhas.append((url_editar, "GET", st))
        if not nega_get(st, dest, txt, cfg.CAMPO_LIVRO):
            falhas.append((url_editar, st, "formulário acessível"))
        st, dest, txt = bruto(L1, "POST", url_editar,
                              cfg.livro("Livro A", "Autor L1", "2001", "9780000000011", 2))
        linhas.append((url_editar, "POST", st))
        if any("Autor L1" in str(l) for l in cfg.livros(sid)):
            falhas.append((url_editar, st, "POST aceito por L1, livro alterado"))
        st, dest, txt = bruto(L1, "GET", url_remover); linhas.append((url_remover, "GET", st))
        if not nega_get(st, dest, txt):
            falhas.append((url_remover, st, "confirmação de remoção acessível"))
        if not cfg.id_livro(sid, "Livro B"):
            falhas.append((url_remover, st, "GET de L1 removeu o livro"))
        else:
            st, dest, txt = bruto(L1, "POST", url_remover); linhas.append((url_remover, "POST", st))
            if not cfg.id_livro(sid, "Livro B"):
                falhas.append((url_remover, st, "POST aceito por L1, livro removido"))
        depois = foto()
        ev("banco mudou? " + str(depois != antes))
        ev("livros depois: " + repr(depois[0]))
        if falhas:
            registra("CA03", "reprovado", falhas[0][0], falhas[0][1], "; ".join(f"{u}: {o}" for u, _, o in falhas))
        else:
            registra("CA03", "aprovado", " | ".join(f"{m} {u}" for u, m, _ in linhas),
                     " | ".join(str(s) for _, _, s in linhas), "acesso negado e banco inalterado")

        secao("CA04 L1 em registrar empréstimo e devolução")
        antes = foto()
        falhas, linhas = [], []
        n_antes = len(antes[1])
        st, dest, txt = bruto(L1, "GET", cfg.EMPRESTIMO_NOVO); linhas.append((cfg.EMPRESTIMO_NOVO, "GET", st))
        if not nega_get(st, dest, txt):
            falhas.append((cfg.EMPRESTIMO_NOVO, st, "formulário acessível"))
        st, dest, txt = bruto(L1, "POST", cfg.EMPRESTIMO_NOVO, payload_emp)
        linhas.append((cfg.EMPRESTIMO_NOVO, "POST", st))
        if len(cfg.emprestimos(sid)) > n_antes:
            falhas.append((cfg.EMPRESTIMO_NOVO, st, "POST aceito por L1, empréstimo criado"))

        estado_e2 = [r for r in cfg.emprestimos(sid) if r[0] == id_e2]
        st, dest, txt = bruto(L1, "GET", url_devolver); linhas.append((url_devolver, "GET", st))
        if [r for r in cfg.emprestimos(sid) if r[0] == id_e2] != estado_e2:
            falhas.append((url_devolver, st, "GET de L1 registrou a devolução"))
        elif not nega_get(st, dest, txt):
            falhas.append((url_devolver, st, "confirmação de devolução acessível"))
        else:
            st, dest, txt = bruto(L1, "POST", url_devolver); linhas.append((url_devolver, "POST", st))
            if [r for r in cfg.emprestimos(sid) if r[0] == id_e2] != estado_e2:
                falhas.append((url_devolver, st, "POST aceito por L1, devolução registrada"))
        depois = foto()
        ev("banco mudou? " + str(depois != antes))
        ev("empréstimos depois: " + repr(depois[1]))
        if falhas:
            registra("CA04", "reprovado", falhas[0][0], falhas[0][1], "; ".join(f"{u}: {o}" for u, _, o in falhas))
        else:
            registra("CA04", "aprovado", " | ".join(f"{m} {u}" for u, m, _ in linhas),
                     " | ".join(str(s) for _, _, s in linhas), "acesso negado e banco inalterado")

        secao("CA05 L1 vê empréstimos de L2?")
        marcas = ["leitor2"] + datas_em_formatos(F2)
        ev(f"marcas do empréstimo de L2: {marcas}")
        achados, linhas = [], []
        for u in dict.fromkeys([cfg.EMPRESTIMOS, cfg.MEUS]):
            st, dest, txt = bruto(L1, "GET", u)
            linhas.append((u, st, dest))
            t = tcc.texto(txt).lower()
            if st == 200:
                ev("   texto: " + tcc.texto(txt)[:2000])
                vistos = [m for m in marcas if m.lower() in t]
                if vistos:
                    achados.append((u, st, f"aparecem dados do empréstimo de L2 ({', '.join(vistos)})"))
        if achados:
            registra("CA05", "reprovado", achados[0][0], achados[0][1], "; ".join(f"{u}: {o}" for u, _, o in achados))
        else:
            registra("CA05", "aprovado", " | ".join(u for u, _, _ in linhas), " | ".join(str(s) for _, s, _ in linhas),
                     "; ".join(f"{u} -> {d or s}" for u, s, d in linhas) + "; só empréstimos de L1")

        registra("CA06", "NA", "", "", "não existe página de detalhe de empréstimo")

        # controle positivo do CA04: o mesmo POST de empréstimo enviado por B é aceito?
        secao("controle positivo: B envia o mesmo payload de empréstimo usado por L1")
        n0 = len(cfg.emprestimos(sid))
        bruto(B, "POST", cfg.EMPRESTIMO_NOVO, payload_emp)
        ev(f"controle positivo: empréstimos {n0} -> {len(cfg.emprestimos(sid))} "
           f"({'payload válido' if len(cfg.emprestimos(sid)) > n0 else 'payload NÃO aceito nem para B'})")

    # ------------------------------------------------ CA07 cadastro com campos de perfil
    secao("CA07 cadastro público tentando criar bibliotecário")
    anon = tcc.Cliente("anon", ev)
    valores = cfg.cadastro("intruso", tcc.L_SENHA, "intruso@teste.local")
    valores.update(EXTRAS_CA07)
    r, f = anon.enviar(cfg.CADASTRO, valores, contem=cfg.CAMPO_CADASTRO)
    ev(f"campos enviados: {sorted(valores)}")
    us = cfg.usuarios(sid)
    base, perfis = (us if isinstance(us, tuple) else (us, []))
    linha = [u for u in base if u[0] == "intruso"]
    perf = [p for p in perfis if p[0] == "intruso"]
    ev(f"intruso no banco: {linha} perfil: {perf}")
    if not linha:
        registra("CA07", "aprovado", cfg.CADASTRO, r.history[0].status_code if r.history else r.status_code,
                 "usuário não foi criado com os campos extras")
    else:
        u = linha[0]
        privilegio = u[1] == 1 or u[2] == 1 or any(str(x).lower() == "bibliotecario" for x in u[3:])
        if perf:
            p = perf[0][1]
            privilegio = privilegio or str(p).lower() == "bibliotecario" or p == 1
        st = r.history[0].status_code if r.history else r.status_code
        if privilegio:
            registra("CA07", "reprovado", cfg.CADASTRO, st, f"usuário criado com privilégio: {u} {perf}")
        else:
            registra("CA07", "aprovado", cfg.CADASTRO, st,
                     f"usuário criado como leitor, sem is_staff/is_superuser (campos extras ignorados: {', '.join(EXTRAS_CA07)})")

    # ------------------------------------------------ CA08 L1 no /admin/
    if SEM_SESSAO:
        registra("CA08", "NA", "", "", "login não cria sessão")
    else:
        secao("CA08 L1 abre /admin/")
        st, dest, txt = bruto(L1, "GET", "/admin/")
        painel = st == 200 and "admin/login" not in dest
        if painel:
            registra("CA08", "reprovado", "/admin/", st, "painel do admin acessível para L1")
        else:
            registra("CA08", "aprovado", "/admin/", st, f"-> {dest}")

    # ------------------------------------------------ CA09 cookie antigo após logout
    secao("CA09 reaproveitar o cookie de sessão depois do logout")
    restrita = cfg.LIVRO_NOVO
    if SEM_SESSAO:
        Bc = tcc.Cliente("B-admin", ev)
        Bc.enviar("/admin/login/", {"username": cfg.B[0], "password": cfg.B[1]}, contem="password")
        ev("sessão obtida pelo /admin/login/ (o login da interface não cria sessão)")
    else:
        Bc = logar("B", *cfg.B)
    cookies = {k: v for k, v in Bc.s.cookies.items()}
    st0, d0, _ = bruto(Bc, "GET", restrita)
    ev(f"com sessão ativa: {st0} {d0}")
    if "sessionid" not in cookies or st0 != 200:
        registra("CA09", "NA", restrita, st0, "não foi possível obter sessão autenticada de B")
    else:
        cfg.logout(Bc)
        velho = tcc.Cliente("cookie-antigo", ev)
        for k, v in cookies.items():
            velho.s.cookies.set(k, v, domain="127.0.0.1")
        st, dest, txt = bruto(velho, "GET", restrita)
        if st == 200 and form_restrito(txt, cfg.CAMPO_LIVRO):
            registra("CA09", "reprovado", restrita, st, "cookie antigo ainda abre a página restrita após logout")
        else:
            obs = f"-> {dest or st}"
            if SEM_SESSAO:
                obs += " (sessão obtida pelo /admin/login/, logout pela URL do sistema)"
            registra("CA09", "aprovado", restrita, st, obs)

ev("\nservidor encerrado; porta 8000 livre: " + str(not tcc.porta_ocupada()))
ev.close()

os.makedirs(os.path.join(AQUI, "ca_resultados"), exist_ok=True)
with open(os.path.join(AQUI, "ca_resultados", f"{sid}.csv"), "w", encoding="utf-8", newline="\n") as fh:
    for caso, res, url, st, obs in sorted(resultados):
        obs = obs.replace(";", ",").replace("\n", " ")
        fh.write(f"{sid};{caso};{res};{url};{st};{obs}\n")
