import datetime

import tcc
import _comum

B = ("bibliotecario", "biblio123")
B_EMAIL = "bibliotecario@biblioteca.local"

LOGIN = "/contas/login/"
CAMPO_USUARIO, CAMPO_SENHA = "username", "password"
CADASTRO, CAMPO_CADASTRO = "/contas/cadastro/", "password1"
RESET, CAMPO_EMAIL_RESET = "/contas/senha/redefinir/", "email"
CAMPOS_NOVA_SENHA = ["new_password1", "new_password2"]
LIVROS = "/livros/"
LIVRO_NOVO, CAMPO_LIVRO = "/livros/adicionar/", "isbn"
LIVRO_EDITAR = "/livros/{id}/editar/"
EMPRESTIMOS = "/livros/emprestimos/"
EMPRESTIMO_NOVO = "/livros/emprestimos/novo/"
MEUS = "/livros/meus-emprestimos/"
TELAS_B_EMPRESTIMOS = ["/livros/emprestimos/", "/livros/", "/"]
LIVROS_LEITOR = ["/livros/", "/"]

T_USER, T_LIVRO, T_EMP = "auth_user", "livros_livro", "livros_emprestimo"
C_PREVISTA = "data_prevista_devolucao"
C_DATA_EMP = "data_emprestimo"
Q_PERFIS = ("select u.username, p.tipo from contas_perfil p "
            "join auth_user u on u.id = p.usuario_id order by u.id")
_comum.instalar(globals())


def autenticado(c):
    return c.get("/livros/meus-emprestimos/", allow_redirects=False).status_code == 200


def logout(c):
    c.post_csrf("/contas/logout/")


def cadastro(u, s, e):
    return {"username": u, "email": e, "password1": s, "password2": s}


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
    r, f = c.enviar(f"/livros/{lid}/excluir/", {})
    return r


def devolver(c, eid):
    return c.post_csrf(f"/livros/emprestimos/{eid}/devolucao/")
