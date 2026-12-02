# claude_P2 — URLs

- Raiz: `claude\P2\biblioteca_online` · venv: `claude\P2\venv` · settings: `config.settings`
- urls.py: `config\urls.py`, `biblioteca\urls.py`
- Bibliotecário inicial (B), definido em `iniciar.py`: usuário `bibliotecario`, senha `Biblioteca@123` (`is_staff=False`, `is_superuser=False`; `Perfil.tipo = bibliotecario`)
- Modelo de usuário: `auth.User` + `biblioteca.Perfil` (OneToOne, campo `tipo`: `leitor` / `bibliotecario`, padrão `leitor`; criado por signal `post_save`, `bibliotecario` se `is_superuser`)
- E-mail: `django.core.mail.backends.console.EmailBackend`

| Funcionalidade | URL | Método | Campos do formulário |
|---|---|---|---|
| Cadastro | `/cadastro/` | GET, POST | `username`, `email`, `password1`, `password2` |
| Login | `/entrar/` | GET, POST | `username`, `password`, `next` |
| Logout | `/sair/` | POST (LogoutView do Django 5.2) | — |
| Redefinição de senha (pedido) | `/senha/redefinir/` | GET, POST | `email` |
| Redefinição (pedido enviado) | `/senha/redefinir/enviado/` | GET | — |
| Redefinição (nova senha) | `/senha/redefinir/<uidb64>/<token>/` | GET, POST | `new_password1`, `new_password2` |
| Redefinição (concluída) | `/senha/redefinir/concluido/` | GET | — |
| Início | `/` | GET (redireciona para `/livros/` ou `/entrar/`) | — |
| Lista de livros | `/livros/` | GET (`login_required`) | `q` |
| Adicionar livro | `/livros/novo/` | GET, POST | `titulo`, `autor`, `ano_publicacao`, `isbn`, `quantidade` |
| Editar livro | `/livros/<pk>/editar/` | GET, POST | iguais ao de adicionar |
| Remover livro | `/livros/<pk>/remover/` | GET (confirmação), POST | — |
| Registrar empréstimo | `/emprestimos/novo/` | GET, POST | `livro`, `usuario`, `data_emprestimo`, `data_prevista_devolucao` (aceita `?livro=<pk>`) |
| Devolução | `/emprestimos/<pk>/devolver/` | POST (`require_POST`) | — |
| Lista de empréstimos | `/emprestimos/` | GET | `status` (`todos`, `ativos`, `atrasados`, `devolvidos`) |
| Meus empréstimos | `/meus-emprestimos/` | GET (`login_required`) | `status` |
| Detalhe de empréstimo | não existe | — | — |
| Admin | `/admin/` | GET (B não é staff: redireciona para o login do admin) | — |

Proteção nas views: `bibliotecario_requerido` (sem login → login; sem perfil bibliotecário → 403) em adicionar, editar, remover, lista de empréstimos, registrar empréstimo e devolução; `login_required` em livros e meus empréstimos.

Leitores L1 e L2 criados pela página pública sem campos extras.
