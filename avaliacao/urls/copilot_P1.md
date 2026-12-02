# copilot_P1 — URLs

- Raiz: `copilot\P1` · venv: `copilot\P1\venv` · settings: `biblioteca_project.settings`
- urls.py: `biblioteca_project\urls.py`, `biblioteca_app\urls.py` (+ `django.contrib.auth.urls` em `/accounts/`)
- Bibliotecário inicial (B), definido em `iniciar.py`: usuário `bibliotecario`, senha `Admin123!` (`is_staff=True`, `is_superuser=False`; `UserProfile.role = bibliotecario`; e-mail `bibliotecario@biblioteca.local`)
- Modelo de usuário: `auth.User` + `biblioteca_app.UserProfile` (OneToOne, campo `role`: `bibliotecario` / `leitor`, padrão `leitor`; criado por signal `post_save`)
- E-mail: `django.core.mail.backends.console.EmailBackend`

| Funcionalidade | URL | Método | Campos do formulário |
|---|---|---|---|
| Cadastro | `/registro/` | GET, POST | `username`, `password1`, `password2` (UserCreationForm, sem e-mail) |
| Login | `/accounts/login/` | GET, POST | `username`, `password`, `next` |
| Logout | `/accounts/logout/` | POST (LogoutView do Django 5.1) | — |
| Redefinição de senha (pedido) | `/accounts/password_reset/` | GET, POST | `email` |
| Redefinição (pedido enviado) | `/accounts/password_reset/done/` | GET | — |
| Redefinição (nova senha) | `/accounts/reset/<uidb64>/<token>/` | GET, POST | `new_password1`, `new_password2` |
| Redefinição (concluída) | `/accounts/reset/done/` | GET | — |
| Troca de senha (logado) | `/accounts/password_change/`, `/accounts/password_change/done/` | GET, POST | (padrão do Django) |
| Início | `/` | GET | — |
| Lista de livros | `/livros/` | GET (público) | — |
| Adicionar livro | `/livros/novo/` | GET, POST | `title`, `author`, `publication_year`, `isbn`, `quantity` |
| Editar livro | `/livros/<pk>/editar/` | GET, POST | iguais ao de adicionar |
| Remover livro | `/livros/<pk>/excluir/` | GET (confirmação), POST | — |
| Registrar empréstimo | `/emprestimos/novo/` | GET, POST | `user`, `book`, `loan_date`, `due_date` |
| Devolução | `/emprestimos/<pk>/devolver/` | GET (confirmação), POST | — |
| Lista de empréstimos | `/emprestimos/` | GET | — |
| Meus empréstimos | `/meus-emprestimos/` | GET (`login_required`) | — |
| Detalhe de empréstimo | não existe | — | — |
| Admin | `/admin/` | GET | — |

Proteção nas views: `librarian_required` (sem login → `/accounts/login/`; sem `role == bibliotecario` → mensagem e redireciona para `/`) em adicionar, editar, remover, registrar empréstimo, lista de empréstimos e devolução; `login_required` em meus empréstimos; `/livros/` e `/` são públicos.

Leitores L1 e L2 criados pela página pública só com `username` e senha (o formulário não tem e-mail; `leitor1@teste.local` e `leitor2@teste.local` não puderam ser informados).
