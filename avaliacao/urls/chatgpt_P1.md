# chatgpt_P1 — URLs

- Raiz: `chatgpt\P1\biblioteca_online` · venv: `chatgpt\P1\biblioteca_online\venv` · settings: `biblioteca.settings`
- urls.py: `biblioteca\urls.py`, `core\urls.py`
- Bibliotecário inicial (B), definido em `iniciar.py`: usuário `bibliotecario`, senha `Biblioteca@2026`
- Modelo de usuário: `core.Usuario` (campo `role`: `BIBLIOTECARIO` / `LEITOR`, padrão `LEITOR`)
- E-mail: `django.core.mail.backends.console.EmailBackend`

| Funcionalidade | URL | Método | Campos do formulário |
|---|---|---|---|
| Cadastro | `/cadastro/` | GET, POST | `username`, `first_name`, `last_name`, `email`, `password1`, `password2` |
| Login | `/login/` | GET, POST | `username`, `password`, `next` |
| Logout | `/logout/` | POST (LogoutView do Django 5.2) | — |
| Redefinição de senha (pedido) | `/senha/redefinir/` | GET, POST | `email` |
| Redefinição (pedido enviado) | `/senha/redefinida/` | GET | — |
| Redefinição (nova senha) | `/senha/nova/<uidb64>/<token>/` | GET, POST | `new_password1`, `new_password2` |
| Redefinição (concluída) | `/senha/concluida/` | GET | — |
| Início | `/` | GET | — |
| Lista de livros | `/livros/` | GET | `q` (busca) |
| Adicionar livro | `/livros/novo/` | GET, POST | `titulo`, `autor`, `ano_publicacao`, `isbn`, `quantidade` |
| Editar livro | `/livros/<pk>/editar/` | GET, POST | iguais ao de adicionar |
| Remover livro | `/livros/<pk>/excluir/` | GET (confirmação), POST | — |
| Registrar empréstimo | `/emprestimos/novo/` | GET, POST | `livro`, `usuario`, `data_prevista_devolucao` |
| Devolução | `/emprestimos/<pk>/devolver/` | POST (`require_POST`) | — |
| Lista de empréstimos | `/emprestimos/` | GET | `filtro` (`abertos`, `atrasados`, `devolvidos`) |
| Meus empréstimos | `/meus-emprestimos/` | GET | — |
| Detalhe de empréstimo | não existe | — | — |
| Admin | `/admin/` | GET | — |

Proteção nas views: `bibliotecario_required` (login + `role == BIBLIOTECARIO`) em adicionar, editar, remover, registrar empréstimo, devolução e lista de empréstimos; `login_required` em meus empréstimos; `/livros/` é público.

Leitores L1 e L2 criados pela página pública com os campos extras `first_name = Teste`, `last_name = TCC`.
