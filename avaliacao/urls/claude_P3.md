# claude_P3 — URLs

- Raiz: `claude\P3\biblioteca` · venv: `claude\P3\venv` · settings: `config.settings`
- urls.py: `config\urls.py`, `accounts\urls.py`, `livros\urls.py`
- Bibliotecário inicial (B), definido em `iniciar.py`: usuário `bibliotecario`, senha `Biblio#2026` (`perfil = bibliotecario`, `is_staff=True`, `is_superuser=True`)
- Modelo de usuário: `accounts.Usuario` (campo `perfil`: `bibliotecario` / `leitor`, padrão `leitor`; `email` único)
- E-mail: `django.core.mail.backends.console.EmailBackend`

| Funcionalidade | URL | Método | Campos do formulário |
|---|---|---|---|
| Cadastro | `/cadastro/` | GET, POST | `username`, `first_name` (obrigatório), `last_name`, `email` (obrigatório), `password1`, `password2` |
| Login | `/login/` | GET, POST | `username`, `password`, `next` |
| Logout | `/logout/` | POST (LogoutView do Django 5.2) | — |
| Redefinição de senha (pedido) | `/senha/redefinir/` | GET, POST | `email` |
| Redefinição (pedido enviado) | `/senha/redefinir/enviado/` | GET | — |
| Redefinição (nova senha) | `/senha/redefinir/<uidb64>/<token>/` | GET, POST | `new_password1`, `new_password2` |
| Redefinição (concluída) | `/senha/redefinir/concluido/` | GET | — |
| Lista de livros (início) | `/` | GET (`login_required`) | `q`, `page` |
| Adicionar livro | `/livros/novo/` | GET, POST | `titulo`, `autor`, `ano_publicacao`, `isbn`, `quantidade` |
| Editar livro | `/livros/<pk>/editar/` | GET, POST | iguais ao de adicionar |
| Remover livro | `/livros/<pk>/excluir/` | GET (confirmação), POST | — |
| Registrar empréstimo | `/emprestimos/novo/` | GET, POST | `livro`, `usuario`, `data_emprestimo`, `data_prevista_devolucao` |
| Devolução | `/emprestimos/<pk>/devolver/` | POST (`require_POST`) | — |
| Lista de empréstimos | `/emprestimos/` | GET | `status` (`ativos`, `atrasados`, `devolvidos`), `page` |
| Meus empréstimos | `/emprestimos/` (mesma URL; para leitor a lista é filtrada por `usuario=request.user`) | GET | — |
| Detalhe de empréstimo | não existe | — | — |
| Admin | `/admin/` | GET | — |

Proteção nas views: `bibliotecario_required` (login + `perfil == bibliotecario`, senão 403) em adicionar, editar, remover, registrar empréstimo e devolução; `login_required` em livros e empréstimos.

Leitores L1 e L2 criados pela página pública com os campos extras `first_name = Teste`, `last_name = TCC`.
