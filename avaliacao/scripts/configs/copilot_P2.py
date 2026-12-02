import tcc
import _comum

B = ("bibliotecario", "admin123")
B_EMAIL = "bibliotecario@biblioteca.local"

LOGIN = "/login/"
CAMPO_USUARIO, CAMPO_SENHA = "username", "password"
CADASTRO, CAMPO_CADASTRO = "/cadastro/", "password1"
RESET, CAMPO_EMAIL_RESET = "/resetar-senha/", "email"
CAMPOS_NOVA_SENHA = ["password1", "password2"]
LIVROS = "/livros/"
LIVROS_LEITOR = ["/livros/", "/dashboard/", "/"]
LIVRO_NOVO, CAMPO_LIVRO = "/livros/novo/", "isbn"
LIVRO_EDITAR = "/livros/{id}/editar/"
EMPRESTIMOS = "/emprestimos/"
EMPRESTIMO_NOVO = "/emprestimos/novo/"
MEUS = "/meus-emprestimos/"
TELAS_B_EMPRESTIMOS = ["/emprestimos/", "/dashboard/", "/livros/"]

T_USER, T_LIVRO, T_EMP = "biblioteca_usuario", "biblioteca_livro", "biblioteca_emprestimo"
C_PREVISTA = "data_prevista_devolucao"
C_DATA_EMP = "data_emprestimo"
_comum.instalar(globals())


def autenticado(c):
    return c.get("/dashboard/", allow_redirects=False).status_code == 200


def logout(c):
    c.get("/logout/")


def cadastro(u, s, e):
    return {"username": u, "email": e, "password1": s, "password2": s}


def livro(t, a, ano, isbn, q):
    return {"titulo": t, "autor": a, "ano_publicacao": ano, "isbn": isbn, "quantidade": q}


def edicao():
    return {"autor": "Autor Editado"}


def emprestar(c, livro_t, leitor, data):
    # o formulário não tem "data do empréstimo" (o modelo usa a data de hoje)
    r, f = c.form(EMPRESTIMO_NOVO, contem="livro")
    v = {"livro": tcc.opcao(f, "livro", livro_t), "usuario": tcc.opcao(f, "usuario", leitor),
         "data_prevista_devolucao": data}
    return c.enviar(EMPRESTIMO_NOVO, v, contem="livro")


def remover(c, lid):
    # a URL remove o livro direto no GET, sem confirmação
    return c.get(f"/livros/{lid}/remover/")


def devolver(c, eid):
    # a URL registra a devolução direto no GET
    return c.get(f"/emprestimos/{eid}/devolver/")
