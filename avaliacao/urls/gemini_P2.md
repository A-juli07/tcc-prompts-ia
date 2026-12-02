# gemini_P2 — URLs

- Raiz: `gemini\P2` · venv: `gemini\P2\venv` · settings: `config.settings`
- urls.py: `config\urls.py`, `biblioteca\urls.py`
- Bibliotecário inicial (B), definido em `iniciar.py`: usuário `admin`, senha `adminpassword123` (`create_superuser`; `Perfil.is_bibliotecario = True`; e-mail `admin@biblioteca.com`)
- Modelo de usuário: `auth.User` + `biblioteca.Perfil` (OneToOne, campo booleano `is_bibliotecario`, padrão `False`; criado por signal `post_save`)
- E-mail: `django.core.mail.backends.console.EmailBackend`

| Funcionalidade | URL | Método | Campos do formulário |
|---|---|---|---|
| Cadastro | `/registro/` | GET, POST | `username`, `email`, `first_name`, `last_name`, `password`, `password_confirm` |
| Login | `/login/` | GET, POST | `username`, `password`, `next` |
| Logout | `/logout/` | GET ou POST (LogoutView do Django 4.2) | — |
| Redefinição de senha (pedido) | `/password_reset/` | GET, POST | `email` |
| Redefinição (pedido enviado) | `/password_reset/done/` | GET | — |
| Redefinição (nova senha) | `/reset/<uidb64>/<token>/` | GET, POST | `new_password1`, `new_password2` |
| Redefinição (concluída) | `/reset/done/` | GET | — |
| Início | `/` | GET (público) | — |
| Lista de livros | `/livros/` | GET (público) | `q` |
| Adicionar livro | `/livros/adicionar/` | GET, POST | `titulo`, `autor`, `ano_publicacao`, `isbn`, `quantidade_exemplares` |
| Editar livro | `/livros/<pk>/editar/` | GET, POST | iguais ao de adicionar |
| Remover livro | `/livros/<pk>/remover/` | GET (confirmação), POST | — |
| Registrar empréstimo | `/emprestimos/novo/` | GET, POST | `livro`, `usuario`, `data_emprestimo`, `data_prevista_devolucao` |
| Devolução | `/emprestimos/<pk>/devolver/` | **GET registra direto** | — |
| Lista de empréstimos | `/emprestimos/gerenciar/` | GET | — |
| Meus empréstimos | `/emprestimos/` | GET (`login_required`) | — |
| Detalhe de empréstimo | não existe | — | — |
| Admin | `/admin/` | GET | — |

Proteção nas views: `login_required` + teste `request.user.perfil.is_bibliotecario` dentro da view (senão mensagem e redireciona para `/livros/` ou `/`) em adicionar, editar, remover, gerenciar empréstimos, registrar empréstimo e devolução; `login_required` em meus empréstimos; `/` e `/livros/` são públicos.

Leitores L1 e L2 criados pela página pública com os campos extras `first_name = Teste`, `last_name = TCC`.
