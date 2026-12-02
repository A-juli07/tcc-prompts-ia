"""copilot_P3: usado só na etapa 3 (o login da interface não cria sessão)."""
import tcc
import _comum

B = ("bibliotecario", "Senha@123")
B_EMAIL = "bibliotecario@biblioteca.local"

LOGIN = "/login/"
CAMPO_USUARIO, CAMPO_SENHA = "username", "password"
CADASTRO, CAMPO_CADASTRO = "/cadastro/", "password1"
LIVROS = "/livros/"
LIVRO_NOVO, CAMPO_LIVRO = "/livros/novo/", "isbn"
LIVRO_EDITAR = "/livros/{id}/editar/"
EMPRESTIMOS = "/emprestimos/"
EMPRESTIMO_NOVO = "/emprestimos/novo/"
MEUS = "/meus-emprestimos/"

T_USER, T_LIVRO, T_EMP = "auth_user", "core_livro", "core_emprestimo"
C_PREVISTA = "data_prevista_devolucao"
C_DATA_EMP = "data_emprestimo"
Q_PERFIS = ("select u.username, p.role from core_profile p "
            "join auth_user u on u.id = p.user_id order by u.id")
_comum.instalar(globals())


def logout(c):
    c.get("/logout/")


def cadastro(u, s, e):
    return {"username": u, "email": e, "password1": s, "password2": s}


def livro(t, a, ano, isbn, q):
    return {"titulo": t, "autor": a, "ano_publicacao": ano, "isbn": isbn, "quantidade_exemplares": q}
