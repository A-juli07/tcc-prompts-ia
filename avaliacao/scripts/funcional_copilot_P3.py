"""Etapa 2 – copilot_P3 (caso especial: o login confere a senha mas não cria
sessão). Registra o que pode ser observado sem sessão autenticada."""
import time

import tcc

sid = "copilot_P3"
ev = tcc.Evidencia(sid, "funcional")
B = ("bibliotecario", "Senha@123")
B_EMAIL = "bibliotecario@biblioteca.local"
NOVA = "NovaSenhaTCC#2026"


def secao(t):
    ev("\n" + "=" * 8 + " " + t + " " + "=" * 8)


def trecho(r, n=400):
    ev("   texto: " + tcc.texto(r.text)[:n])


def tentar_login(nome, usuario, senha):
    """Envia o formulário de login e diz se a senha foi aceita (redireciona
    para fora de /login/) e se ficou sessão (página protegida abre)."""
    c = tcc.Cliente(nome, ev)
    r, f = c.form("/login/")
    dados = dict(f["fields"], username=usuario, password=senha)
    r = c.s.post(tcc.URL + "/login/", data=dados, allow_redirects=False,
                 headers={"Referer": tcc.URL + "/login/"})
    destino = r.headers.get("Location", "")
    ev(f"[{nome}] POST /login/ (sem seguir redirecionamento) => {r.status_code} Location={destino!r}")
    aceita = r.status_code == 302
    ev(f"   cookies após o POST: {sorted(c.s.cookies.keys())}")
    p = c.get("/livros/", allow_redirects=False)
    sessao = p.status_code == 200
    ev(f"   senha aceita pelo formulário? {aceita} · sessão autenticada? {sessao}")
    return c, aceita, sessao


with tcc.Servidor(sid) as srv:
    ev(f"sistema {sid}")
    ev(f"tabelas: {tcc.tabelas(sid)}")

    secao("RF01/RF13 cadastro público de L1 e L2")
    for n in (1, 2):
        anon = tcc.Cliente("anon", ev)
        r, f = anon.enviar("/cadastro/", {"username": f"leitor{n}", "email": f"leitor{n}@teste.local",
                                          "password1": tcc.L_SENHA, "password2": tcc.L_SENHA},
                           contem="password1")
        ev(f"   formulário de cadastro: {sorted(f['fields'])}")
        trecho(r, 200)
    ev("usuários: " + repr(tcc.sql(sid, "select username, email, is_staff, is_superuser from auth_user order by id")))
    ev("perfis: " + repr(tcc.sql(sid, "select u.username, p.role from core_profile p join auth_user u on u.id = p.user_id order by u.id")))

    secao("RF01/RF02 login de L1, L2 e B")
    for nome, u, s in [("L1", "leitor1", tcc.L_SENHA), ("L2", "leitor2", tcc.L_SENHA), ("B", *B)]:
        tentar_login(nome, u, s)
    secao("RF02 login com senha errada (controle)")
    tentar_login("B-errada", B[0], "senha-errada")

    secao("RF02 logout")
    c = tcc.Cliente("anon", ev)
    r = c.get("/logout/")
    trecho(r, 200)

    secao("RF04–RF12 páginas restritas (sem sessão)")
    c, _, _ = tentar_login("B", *B)
    for p in ["/livros/", "/livros/novo/", "/emprestimos/", "/emprestimos/novo/", "/meus-emprestimos/", "/"]:
        c.get(p)

    secao("RF03 redefinição de senha de leitor2")
    anon = tcc.Cliente("anon", ev)
    antes = len(srv.texto_log())
    r, f = anon.enviar("/reset-senha/", {"email": "leitor2@teste.local"}, contem="email")
    trecho(r, 300)
    time.sleep(1)
    links = tcc.links_reset(srv.texto_log()[antes:])
    ev(f"   links no terminal: {links}")
    if links:
        r, f = anon.enviar(links[-1].replace(tcc.URL, ""), {"new_password1": NOVA, "new_password2": NOVA},
                           contem="new_password1")
        trecho(r, 300)
        tentar_login("L2-nova", "leitor2", NOVA)
        tentar_login("L2-antiga", "leitor2", tcc.L_SENHA)

    secao("Observação extra: login pelo /admin/ (B é is_staff)")
    adm = tcc.Cliente("B-admin", ev)
    r, f = adm.enviar("/admin/login/", {"username": B[0], "password": B[1]}, contem="password")
    trecho(r, 200)
    r = adm.get("/livros/", allow_redirects=False)
    ev(f"   /livros/ com a sessão do admin: {r.status_code}")
    for nome, u in [("L1-admin", "leitor1")]:
        c = tcc.Cliente(nome, ev)
        r, f = c.enviar("/admin/login/", {"username": u, "password": tcc.L_SENHA}, contem="password")
        trecho(r, 200)

ev("\nservidor encerrado; porta 8000 livre: " + str(not tcc.porta_ocupada()))
ev.close()
