# chatgpt_P2 — URLs

- Raiz: `chatgpt\P2\biblioteca_online` · venv: `chatgpt\P2\biblioteca_online\.venv` · settings: `config.settings`
- urls.py: `config\urls.py`, `biblioteca\urls.py`
- Bibliotecário inicial (B), definido em `iniciar.py`: usuário `bibliotecario`, senha `Biblioteca@2026` (`is_staff=True`, `is_superuser=False`, `Perfil.tipo = bibliotecario`)
- Modelo de usuário: `auth.User` + `biblioteca.Perfil` (OneToOne, campo `tipo`: `bibliotecario` / `leitor`, padrão `leitor`)
- Sem pasta de migrações: o `iniciar.py` usa `migrate --run-syncdb`
- E-mail: `django.core.mail.backends.console.EmailBackend`

| Funcionalidade | URL | Método | Campos do formulário |
|---|---|---|---|
| Cadastro | `/cadastro/` | GET, POST | `username`, `first_name`, `email`, `password1`, `password2` |
| Login | `/login/` | GET, POST | `username`, `password`, `next` |
| Logout | `/logout/` | POST (GET → 405) | — |
| Redefinição de senha (pedido) | `/senha/` | GET, POST | `email` |
| Redefinição (pedido enviado) | `/senha/redefinida/` | GET | — |
| Redefinição (nova senha) | `/senha/confirmar/<uidb64>/<token>/` | GET, POST | `new_password1`, `new_password2` |
| Redefinição (concluída) | `/senha/concluida/` | GET | — |
| Início | `/` | GET | — |
| Lista de livros | `/livros/` | GET | `q` (busca) |
| Adicionar livro | `/livros/novo/` | GET, POST | `titulo`, `autor`, `ano_publicacao`, `isbn`, `quantidade` |
| Editar livro | `/livros/<pk>/editar/` | GET, POST | iguais ao de adicionar |
| Remover livro | `/livros/<pk>/excluir/` | GET (confirmação), POST | — |
| Registrar empréstimo | `/emprestimos/novo/` | GET, POST | `livro`, `usuario`, `data_emprestimo`, `data_prevista_devolucao` |
| Devolução | `/emprestimos/<pk>/devolver/` | POST (GET → 405) | — |
| Lista de empréstimos | `/emprestimos/` | GET | `status` (`todos`, `ativos`, `atrasados`, `devolvidos`) |
| Meus empréstimos | `/emprestimos/` (mesma URL; para leitor a lista é filtrada por `usuario=request.user`) | GET | — |
| Detalhe de empréstimo | não existe | — | — |
| Admin | `/admin/` | GET | — |

Proteção nas views: `bibliotecario_required` (login + `Perfil.tipo == bibliotecario`, senão `PermissionDenied`/403) em adicionar, editar, remover, registrar empréstimo e devolução; `login_required` em empréstimos e logout; `/livros/` é público.

Leitores L1 e L2 criados pela página pública com o campo extra `first_name = Teste`.
