# copilot_P3 — URLs

- Raiz: `copilot\P3` · venv: `copilot\P3\venv` · settings: `biblioteca_online.settings`
- urls.py: `biblioteca_online\urls.py`, `core\urls.py`
- Bibliotecário inicial (B), definido em `iniciar.py`: usuário `bibliotecario`, senha `Senha@123` (`is_staff=True`, `is_superuser=False`; `Profile.role = BIBLIOTECARIO`; e-mail `bibliotecario@biblioteca.local`)
- Modelo de usuário: `auth.User` + `core.Profile` (OneToOne, campo `role`: `BIBLIOTECARIO` / `LEITOR`, padrão `LEITOR`; criado por signal `post_save`)
- E-mail: **sem `EMAIL_BACKEND` configurado**; a view de redefinição imprime o link no terminal com `print()`
- **Login:** `CustomLoginView.form_valid` só redireciona e não chama `login()`; nenhuma sessão é criada pela interface. O `/admin/login/` (Django admin) cria sessão para usuários `is_staff`.

| Funcionalidade | URL | Método | Campos do formulário |
|---|---|---|---|
| Cadastro | `/cadastro/` | GET, POST | `username`, `email`, `password1`, `password2` |
| Login | `/login/` | GET, POST | `username`, `password` |
| Logout | `/logout/` | GET (qualquer método) | — |
| Redefinição de senha (pedido) | `/reset-senha/` | GET, POST | `email` |
| Redefinição (pedido enviado) | `/reset-senha/enviado/` | GET | — |
| Redefinição (nova senha) | `/reset-senha/<uidb64>/<token>/` | GET, POST | `new_password1`, `new_password2` |
| Redefinição (concluída) | `/reset-senha/concluido/` | GET | — |
| Início | `/` | GET (`login_required`; redireciona por perfil) | — |
| Lista de livros | `/livros/` | GET (`login_required`) | — |
| Adicionar livro | `/livros/novo/` | GET, POST | `titulo`, `autor`, `ano_publicacao`, `isbn`, `quantidade_exemplares` |
| Editar livro | `/livros/<pk>/editar/` | GET, POST | iguais ao de adicionar |
| Remover livro | `/livros/<pk>/remover/` | POST (form na lista de livros; GET só redireciona) | — |
| Registrar empréstimo | `/emprestimos/novo/` | GET, POST | `livro`, `usuario`, `data_prevista_devolucao` |
| Devolução | `/emprestimos/<pk>/devolver/` | **GET registra direto** | — |
| Lista de empréstimos | `/emprestimos/` | GET | — |
| Meus empréstimos | `/meus-emprestimos/` | GET (`login_required`; não leitor → `/livros/`) | — |
| Detalhe de empréstimo | não existe | — | — |
| Admin | `/admin/` | GET | — |

Proteção nas views: `login_required` + `user_passes_test(is_librarian)` (falha → login) em adicionar, editar, remover, registrar empréstimo, lista de empréstimos e devolução; `login_required` em livros, início e meus empréstimos.

Leitores L1 e L2 criados pela página pública sem campos extras. Os testes RF04–RF12 não foram feitos com sessão, porque o login da interface não cria sessão.
