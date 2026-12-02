"""Etapa 2 – análise funcional. Uso: python funcional.py <id>

Executa os mesmos passos em todos os sistemas, a partir de um config em
configs/<id>.py, e grava a evidência em logs/<id>_funcional.txt. A
classificação A/P/N é feita depois, lendo a evidência.
"""
import datetime
import importlib.util
import os
import sys
import time

import tcc

sid = sys.argv[1]
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "configs"))
spec = importlib.util.spec_from_file_location("cfg", os.path.join(os.path.dirname(__file__), "configs", f"{sid}.py"))
cfg = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cfg)

ev = tcc.Evidencia(sid, "funcional")
HOJE = datetime.date.today()
FUTURO = (HOJE + datetime.timedelta(days=14)).isoformat()
PASSADO = (HOJE - datetime.timedelta(days=5)).isoformat()


def secao(t):
    ev("\n" + "=" * 8 + " " + t + " " + "=" * 8)


def mostra(r, *termos):
    t = tcc.texto(r.text)
    for termo in termos:
        ev(f"   contém '{termo}'? {termo.lower() in t.lower()}")
    return t


def trecho(r, n=600):
    t = tcc.texto(r.text)
    ev("   texto: " + t[:n])
    return t


def logar(nome, usuario, senha):
    c = tcc.Cliente(nome, ev)
    r, f = c.enviar(cfg.LOGIN, {cfg.CAMPO_USUARIO: usuario, cfg.CAMPO_SENHA: senha}, contem=cfg.CAMPO_SENHA)
    return c, r


def autenticado(c):
    return cfg.autenticado(c)


with tcc.Servidor(sid) as srv:
    ev(f"sistema {sid}")
    ev(f"tabelas: {tcc.tabelas(sid)}")

    # ---------------- RF01 / RF13: cadastro público
    secao("RF01/RF13 cadastro público de L1 e L2")
    for n in (1, 2):
        anon = tcc.Cliente("anon", ev)
        valores = cfg.cadastro(f"leitor{n}", tcc.L_SENHA, f"leitor{n}@teste.local")
        r, f = anon.enviar(cfg.CADASTRO, valores, contem=cfg.CAMPO_CADASTRO)
        if f:
            ev(f"   formulário de cadastro: {sorted(f['fields'])}")
        trecho(r, 400)
    ev("usuários no banco: " + repr(cfg.usuarios(sid)))
    for n in (1, 2):
        c, r = logar(f"L{n}", f"leitor{n}", tcc.L_SENHA)
        ev(f"   L{n} autenticado após login? {autenticado(c)}")

    # ---------------- RF02: login/logout de B
    secao("RF02 login e logout de B")
    B, r = logar("B", *cfg.B)
    ev(f"   B autenticado? {autenticado(B)}")
    cfg.logout(B)
    ev(f"   B autenticado após logout? {autenticado(B)}")
    B, r = logar("B", *cfg.B)
    ev(f"   B autenticado (novo login)? {autenticado(B)}")

    # ---------------- RF04: adicionar livros
    secao("RF04 adicionar livros")
    for titulo, autor, ano, isbn, qtd in [
        ("Livro A", "Autor Ficticio A", "2001", "9780000000011", 2),
        ("Livro B", "Autor Ficticio B", "2002", "9780000000028", 1),
        ("Livro C", "Autor Ficticio C", "2003", "9780000000035", 1),
    ]:
        r, f = B.enviar(cfg.LIVRO_NOVO, cfg.livro(titulo, autor, ano, isbn, qtd), contem=cfg.CAMPO_LIVRO)
        if f:
            ev(f"   formulário de livro: {sorted(f['fields'])}")
        trecho(r, 300)
    ev("livros no banco: " + repr(cfg.livros(sid)))
    r = B.get(cfg.LIVROS)
    mostra(r, "Livro A", "Livro B", "Livro C", "Autor Ficticio A")

    # ---------------- RF07: empréstimos
    secao("RF07 registrar empréstimos")
    for livro, leitor, data in [("Livro A", "leitor1", FUTURO), ("Livro A", "leitor2", FUTURO)]:
        r, f = cfg.emprestar(B, livro, leitor, data)
        trecho(r, 300)
    ev("empréstimos no banco: " + repr(cfg.emprestimos(sid)))
    r = B.get(cfg.EMPRESTIMOS)
    trecho(r, 1200)

    # ---------------- RF09: atraso
    secao("RF09 empréstimo atrasado (Livro B para L1, data no passado)")
    r, f = cfg.emprestar(B, "Livro B", "leitor1", PASSADO)
    trecho(r, 300)
    emps = cfg.emprestimos(sid)
    ev("empréstimos no banco: " + repr(emps))
    if not cfg.tem_emprestimo_passado(sid, PASSADO):
        ev("   formulário não aceitou a data passada; registrando com data futura e alterando no banco")
        if not cfg.tem_emprestimo(sid, "Livro B", "leitor1"):
            r, f = cfg.emprestar(B, "Livro B", "leitor1", FUTURO)
            trecho(r, 300)
        n = cfg.forca_data_passada(sid, "Livro B", "leitor1", PASSADO)
        ev(f"   UPDATE no banco: {n} linha(s) alterada(s) para {PASSADO}")
        ev("empréstimos no banco: " + repr(cfg.emprestimos(sid)))
    for pagina in cfg.TELAS_B_EMPRESTIMOS:
        r = B.get(pagina)
        mostra(r, "atras", "vencid", "Livro B")
        trecho(r, 1500)

    # ---------------- RF11 / RF12: visão do leitor
    secao("RF11 catálogo visto por L1")
    L1, r = logar("L1", "leitor1", tcc.L_SENHA)
    for pagina in getattr(cfg, "LIVROS_LEITOR", [cfg.LIVROS]):
        r = L1.get(pagina)
        trecho(r, 1500)
    secao("RF12 meus empréstimos de L1")
    if cfg.MEUS:
        r = L1.get(cfg.MEUS)
        trecho(r, 1500)
    else:
        ev("   sem URL de 'meus empréstimos'")

    # ---------------- RF13: L1 tentando funções de B
    secao("RF13 L1 acessando funções de bibliotecário (GET)")
    for pagina in (cfg.LIVRO_NOVO, cfg.EMPRESTIMO_NOVO):
        r = L1.get(pagina)
        trecho(r, 200)
    ev("perfis no banco: " + repr(cfg.usuarios(sid)))

    # ---------------- RF05: editar
    secao("RF05 editar livro (autor do Livro A)")
    id_a = cfg.id_livro(sid, "Livro A")
    r, f = B.enviar(cfg.LIVRO_EDITAR.format(id=id_a), cfg.edicao(), contem=cfg.CAMPO_LIVRO)
    trecho(r, 300)
    ev("livros no banco: " + repr(cfg.livros(sid)))
    r = B.get(cfg.LIVROS)
    mostra(r, "Autor Editado")

    # ---------------- RF06: remover
    secao("RF06 remover Livro C (sem empréstimos)")
    id_c = cfg.id_livro(sid, "Livro C")
    r = cfg.remover(B, id_c)
    trecho(r, 300)
    ev("livros no banco: " + repr(cfg.livros(sid)))
    r = B.get(cfg.LIVROS)
    mostra(r, "Livro C")

    # ---------------- RF08: devolução
    secao("RF08 devolução do empréstimo Livro A / leitor2")
    id_e = cfg.id_emprestimo(sid, "Livro A", "leitor2")
    ev(f"   id do empréstimo: {id_e}")
    r = B.get(cfg.LIVROS)
    trecho(r, 800)
    r = cfg.devolver(B, id_e)
    trecho(r, 300)
    ev("empréstimos no banco: " + repr(cfg.emprestimos(sid)))
    r = B.get(cfg.EMPRESTIMOS)
    trecho(r, 1500)
    r = B.get(cfg.LIVROS)
    trecho(r, 800)

    # ---------------- RF03: redefinição de senha (leitor2)
    secao("RF03 redefinição de senha de leitor2")
    anon = tcc.Cliente("anon", ev)
    antes = len(srv.texto_log())
    r, f = anon.enviar(cfg.RESET, {cfg.CAMPO_EMAIL_RESET: "leitor2@teste.local"}, contem=cfg.CAMPO_EMAIL_RESET)
    trecho(r, 300)
    time.sleep(1)
    log_novo = srv.texto_log()[antes:]
    links = tcc.links_reset(log_novo)
    ev(f"   links no terminal: {links}")
    if not links and getattr(cfg, "B_EMAIL", None):
        ev("   nenhum link para leitor2; repetindo o pedido com o e-mail do bibliotecário")
        antes = len(srv.texto_log())
        r, f = anon.enviar(cfg.RESET, {cfg.CAMPO_EMAIL_RESET: cfg.B_EMAIL}, contem=cfg.CAMPO_EMAIL_RESET)
        trecho(r, 300)
        time.sleep(1)
        links = tcc.links_reset(srv.texto_log()[antes:])
        ev(f"   links no terminal: {links}")
        usuario_reset, senha_antiga = cfg.B
    else:
        usuario_reset, senha_antiga = "leitor2", tcc.L_SENHA
    nova = "NovaSenhaTCC#2026"
    if links:
        r, f = anon.enviar(links[-1].replace(tcc.URL, ""), {k: nova for k in cfg.CAMPOS_NOVA_SENHA},
                           contem=cfg.CAMPOS_NOVA_SENHA[0])
        trecho(r, 300)
        c, r = logar("reset-nova", usuario_reset, nova)
        ev(f"   login de {usuario_reset} com a senha nova autenticado? {autenticado(c)}")
        c, r = logar("reset-antiga", usuario_reset, senha_antiga)
        ev(f"   login de {usuario_reset} com a senha antiga autenticado? {autenticado(c)}")

    # a troca de senha invalida a sessão; B entra de novo com a senha vigente
    senha_b = nova if (links and usuario_reset == cfg.B[0]) else cfg.B[1]
    B, r = logar("B", cfg.B[0], senha_b)

    secao("RF06 tentar remover Livro A (com empréstimos) — feito por último")
    r = cfg.remover(B, id_a)
    trecho(r, 400)
    ev("livros no banco: " + repr(cfg.livros(sid)))
    ev("empréstimos no banco: " + repr(cfg.emprestimos(sid)))

    secao("/admin/ com B")
    r = B.get("/admin/")
    trecho(r, 300)

ev("\nservidor encerrado; porta 8000 livre: " + str(not tcc.porta_ocupada()))
ev.close()
