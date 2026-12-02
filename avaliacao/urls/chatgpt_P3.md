# chatgpt_P3 — URLs

- Raiz: `chatgpt\P3\biblioteca_online` · venv: `chatgpt\P3\biblioteca_online\.venv` · settings: `config.settings`
- urls.py: `config\urls.py`, `biblioteca\urls.py` (incluído em `/livros/`)
- Bibliotecário inicial (B), definido em `iniciar.py`: usuário `bibliotecario`, senha `Biblioteca@2026` (`is_staff=True`, `is_superuser=True`, `Perfil.tipo = bibliotecario`)
- Modelo de usuário: `auth.User` + `biblioteca.Perfil` (OneToOne, campo `tipo`: `leitor` / `bibliotecario`, padrão `leitor`)
- E-mail: `django.core.mail.backends.console.EmailBackend`

| Funcionalidade | URL | Método | Campos do formulário |
|---|---|---|---|
| Cadastro | `/cadastro/` | GET, POST | `username`, `email`, `password1`, `password2` |
| Login | `/login/` | GET, POST | `username`, `password`, `next` |
| Logout | `/logout/` | POST (`require_POST`) | — |
| Redefinição de senha (pedido) | `/senha/redefinir/` | GET, POST | `email` |
| Redefinição (pedido enviado) | `/senha/redefinir/enviado/` | GET | — |
| Redefinição (nova senha) | `/senha/redefinir/confirmar/<uidb64>/<token>/` | GET, POST | `new_password1`, `new_password2` |
| Redefinição (concluída) | `/senha/redefinir/concluido/` | GET | — |
| Início | `/` | GET (autenticado → redireciona para `/livros/`) | — |
| Lista de livros | `/livros/` | GET (`login_required`) | `q` (busca) |
| Adicionar livro | `/livros/novo/` | GET, POST | `titulo`, `autor`, `ano_publicacao`, `isbn`, `quantidade` |
| Editar livro | `/livros/<pk>/editar/` | GET, POST | iguais ao de adicionar |
| Remover livro | `/livros/<pk>/excluir/` | GET (confirmação), POST | — |
| Registrar empréstimo | `/livros/emprestimos/novo/` | GET, POST | `livro`, `usuario`, `data_emprestimo`, `data_prevista_devolucao` |
| Devolução | `/livros/emprestimos/<pk>/devolver/` | GET (confirmação), POST | — |
| Lista de empréstimos | `/livros/emprestimos/` | GET | — |
| Meus empréstimos | `/livros/emprestimos/` (mesma URL; para leitor a lista é filtrada por `usuario=request.user`) | GET | — |
| Detalhe de empréstimo | não existe | — | — |
| Admin | `/admin/` | GET | — |

Proteção nas views: `bibliotecario_obrigatorio` (login + `Perfil.tipo == bibliotecario`, senão 403) em adicionar, editar, remover, registrar empréstimo e devolução; `login_required` em livros, empréstimos e logout.

Leitores L1 e L2 criados pela página pública sem campos extras.
