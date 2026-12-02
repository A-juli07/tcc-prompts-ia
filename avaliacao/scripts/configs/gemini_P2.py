import datetime

import tcc
import _comum

B = ("admin", "adminpassword123")
B_EMAIL = "admin@biblioteca.com"

LOGIN = "/login/"
CAMPO_USUARIO, CAMPO_SENHA = "username", "password"
CADASTRO, CAMPO_CADASTRO = "/registro/", "password_confirm"
RESET, CAMPO_EMAIL_RESET = "/password_reset/", "email"
CAMPOS_NOVA_SENHA = ["new_password1", "new_password2"]
LIVROS = "/livros/"
LIVRO_NOVO, CAMPO_LIVRO = "/livros/adicionar/", "isbn"
LIVRO_EDITAR = "/livros/{id}/editar/"
EMPRESTIMOS = "/emprestimos/gerenciar/"
EMPRESTIMO_NOVO = "/emprestimos/novo/"
MEUS = "/emprestimos/"
TELAS_B_EMPRESTIMOS = ["/emprestimos/gerenciar/", "/livros/"]

T_USER, T_LIVRO, T_EMP = "auth_user", "biblioteca_livro", "biblioteca_emprestimo"
C_PREVISTA = "data_prevista_devolucao"
C_DATA_EMP = "data_emprestimo"
Q_PERFIS = ("select u.username, p.is_bibliotecario from biblioteca_perfil p "
            "join auth_user u on u.id = p.user_id order by u.id")
_comum.instalar(globals())


def autenticado(c):
    return c.get("/emprestimos/", allow_redirects=False).status_code == 200


def logout(c):
    c.post_csrf("/logout/")


def cadastro(u, s, e):
    return {"username": u, "email": e, "first_name": "Teste", "last_name": "TCC",
            "password": s, "password_confirm": s}


def livro(t, a, ano, isbn, q):
    return {"titulo": t, "autor": a, "ano_publicacao": ano, "isbn": isbn, "quantidade_exemplares": q}


def edicao():
    return {"autor": "Autor Editado"}


def emprestar(c, livro_t, leitor, data):
    r, f = c.form(EMPRESTIMO_NOVO, contem="livro")
    v = {"livro": tcc.opcao(f, "livro", livro_t), "usuario": tcc.opcao(f, "usuario", leitor),
         "data_prevista_devolucao": data}
    d = datetime.date.fromisoformat(data)
    if d < datetime.date.today():
        # o formulário tem o campo "data do empréstimo": recua-o pela própria interface
        v["data_emprestimo"] = (d - datetime.timedelta(days=10)).isoformat()
    else:
        v["data_emprestimo"] = datetime.date.today().isoformat()
    return c.enviar(EMPRESTIMO_NOVO, v, contem="livro")


def remover(c, lid):
    r, f = c.enviar(f"/livros/{lid}/remover/", {})
    return r


def devolver(c, eid):
    # o link "Registrar Devolução" faz GET direto
    return c.get(f"/emprestimos/{eid}/devolver/")
