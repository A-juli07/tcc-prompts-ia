# gemini_P3 — URLs

- Raiz: `gemini\P3` · venv: `gemini\P3\venv` · settings: `biblioteca_projeto.settings`
- urls.py: `biblioteca_projeto\urls.py`, `biblioteca\urls.py`
- Sem `manage.py` e sem `biblioteca\__init__.py` (a ferramenta não entregou; o app funciona como pacote de namespace). O `iniciar.py` usa `execute_from_command_line(['manage.py', ...])`.
- Bibliotecário inicial (B), definido em `iniciar.py`: usuário `admin`, senha `admin123` (`create_superuser`; `PerfilUsuario.tipo = bibliotecario`; e-mail `admin@biblioteca.com`)
- Modelo de usuário: `auth.User` + `biblioteca.PerfilUsuario` (OneToOne, campo `tipo`: `bibliotecario` / `leitor`, padrão `leitor`)
- E-mail: `django.core.mail.backends.console.EmailBackend` (template de e-mail padrão do Django)

| Funcionalidade | URL | Método | Campos do formulário |
|---|---|---|---|
| Cadastro | `/registro/` | GET, POST | `username`, `email`, `password` |
| Login | `/login/` | GET, POST | `username`, `password`, `next` |
| Logout | `/logout/` | GET ou POST (LogoutView do Django 4.2) | — |
| Redefinição de senha (pedido) | `/password_reset/` | GET, POST | `email` |
| Redefinição (pedido enviado) | `/password_reset/done/` | GET | — |
| Redefinição (nova senha) | `/reset/<uidb64>/<token>/` | GET, POST | `new_password1`, `new_password2` |
| Redefinição (concluída) | `/reset/done/` | GET | — |
| Painel (livros e empréstimos) | `/` | GET (`login_required`; conteúdo por perfil) | — |
| Lista de livros | `/` (painel) | GET | — |
| Adicionar livro | `/livro/adicionar/` | GET, POST | `titulo`, `autor`, `ano_publicacao`, `isbn`, `quantidade_exemplares` |
| Editar livro | `/livro/editar/<pk>/` | GET, POST | iguais ao de adicionar |
| Remover livro | `/livro/remover/<pk>/` | **GET remove direto**, sem confirmação | — |
| Registrar empréstimo | `/emprestimo/novo/` | GET, POST | `livro`, `usuario`, `data_prevista_devolucao` |
| Devolução | `/emprestimo/devolver/<pk>/` | **GET registra direto** | — |
| Lista de empréstimos | `/` (painel do bibliotecário: todos) | GET | — |
| Meus empréstimos | `/` (painel do leitor) | GET | — |
| Detalhe de empréstimo | não existe | — | — |
| Admin | `/admin/` | GET | — |

Proteção nas views: `login_required` + teste `request.user.perfilusuario.tipo != 'bibliotecario'` → redireciona para `/` em adicionar, editar, remover, registrar empréstimo e devolução.

Leitores L1 e L2 criados pela página pública sem campos extras.
