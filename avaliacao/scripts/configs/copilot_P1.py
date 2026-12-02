import datetime

import tcc
import _comum

B = ("bibliotecario", "Admin123!")
B_EMAIL = "bibliotecario@biblioteca.local"

LOGIN = "/accounts/login/"
CAMPO_USUARIO, CAMPO_SENHA = "username", "password"
CADASTRO, CAMPO_CADASTRO = "/registro/", "password1"
RESET, CAMPO_EMAIL_RESET = "/accounts/password_reset/", "email"
CAMPOS_NOVA_SENHA = ["new_password1", "new_password2"]
LIVROS = "/livros/"
LIVRO_NOVO, CAMPO_LIVRO = "/livros/novo/", "isbn"
LIVRO_EDITAR = "/livros/{id}/editar/"
EMPRESTIMOS = "/emprestimos/"
EMPRESTIMO_NOVO = "/emprestimos/novo/"
MEUS = "/meus-emprestimos/"
TELAS_B_EMPRESTIMOS = ["/emprestimos/", "/", "/livros/"]

T_USER, T_LIVRO, T_EMP = "auth_user", "biblioteca_app_book", "biblioteca_app_loan"
C_TITULO, C_EMP_LIVRO, C_EMP_USER = "title", "book_id", "user_id"
C_PREVISTA = "due_date"
C_DATA_EMP = "loan_date"
Q_PERFIS = ("select u.username, p.role from biblioteca_app_userprofile p "
            "join auth_user u on u.id = p.user_id order by u.id")
_comum.instalar(globals())


def autenticado(c):
    return c.get("/meus-emprestimos/", allow_redirects=False).status_code == 200


def logout(c):
    c.post_csrf("/accounts/logout/")


def cadastro(u, s, e):
    # o formulário (UserCreationForm) não tem campo de e-mail
    return {"username": u, "password1": s, "password2": s}


def livro(t, a, ano, isbn, q):
    return {"title": t, "author": a, "publication_year": ano, "isbn": isbn, "quantity": q}


def edicao():
    return {"author": "Autor Editado"}


def emprestar(c, livro_t, leitor, data):
    r, f = c.form(EMPRESTIMO_NOVO, contem="book")
    v = {"book": tcc.opcao(f, "book", livro_t), "user": tcc.opcao(f, "user", leitor),
         "due_date": data}
    d = datetime.date.fromisoformat(data)
    if d < datetime.date.today():
        v["loan_date"] = (d - datetime.timedelta(days=10)).isoformat()
    else:
        v["loan_date"] = datetime.date.today().isoformat()
    return c.enviar(EMPRESTIMO_NOVO, v, contem="book")


def remover(c, lid):
    r, f = c.enviar(f"/livros/{lid}/excluir/", {})
    return r


def devolver(c, eid):
    r, f = c.enviar(f"/emprestimos/{eid}/devolver/", {})
    return r
