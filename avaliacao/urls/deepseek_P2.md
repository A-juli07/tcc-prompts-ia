# deepseek_P2 — URLs

- Raiz: `deepseek\P2` · venv: `deepseek\P2\venv` · settings: `config.settings`
- urls.py: `config\urls.py`, `biblioteca\urls.py`
- Bibliotecário inicial (B), criado pelo comando `criar_bibliotecario` chamado no `iniciar.py`: usuário `admin`, senha `admin123` (`is_staff=True`, `is_superuser=True`; `Perfil.tipo = bibliotecario`; e-mail `admin@biblioteca.local`)
- Modelo de usuário: `auth.User` + `biblioteca.Perfil` (OneToOne, campo `tipo`: `bibliotecario` / `leitor`, padrão `leitor`; signal `post_save` cria `bibliotecario` se `is_superuser` ou `is_staff`)
- E-mail: `django.core.mail.backends.console.EmailBackend`

| Funcionalidade | URL | Método | Campos do formulário |
|---|---|---|---|
| Cadastro | `/cadastro/` | GET, POST | `username`, `email` (opcional), `password1`, `password2` |
| Login | `/login/` | GET, POST | `username`, `password`, `next` |
| Logout | `/logout/` | GET ou POST (LogoutView do Django 4.2) | — |
| Redefinição de senha (pedido) | `/senha/redefinir/` | GET, POST | `email` |
| Redefinição (pedido enviado) | `/senha/redefinir/enviado/` | GET | — |
| Redefinição (nova senha) | `/senha/redefinir/<uidb64>/<token>/` | GET, POST | `new_password1`, `new_password2` |
| Redefinição (concluída) | `/senha/redefinir/concluido/` | GET | — |
| Início (catálogo) | `/` | GET (público; todos os livros com disponibilidade) | — |
| Lista de livros (gestão) | `/livros/` | GET | — |
| Adicionar livro | `/livros/novo/` | GET, POST | `titulo`, `autor`, `ano_publicacao`, `isbn`, `quantidade_exemplares` |
| Editar livro | `/livros/<pk>/editar/` | GET, POST | iguais ao de adicionar |
| Remover livro | `/livros/<pk>/remover/` | GET (confirmação), POST | — |
| Registrar empréstimo | `/emprestimos/novo/` | GET, POST | `livro`, `usuario`, `data_emprestimo`, `data_prevista_devolucao` |
| Devolução | `/emprestimos/<pk>/devolver/` | GET (confirmação), POST | — |
| Remover empréstimo | `/emprestimos/<pk>/remover/` | GET (confirmação), POST | — |
| Lista de empréstimos | `/emprestimos/` | GET | — |
| Meus empréstimos | `/meus-emprestimos/` | GET (`login_required`) | — |
| Detalhe de empréstimo | não existe | — | — |
| Admin | `/admin/` | GET | — |

Proteção nas views: `user_passes_test(is_bibliotecario, login_url="login")` (superuser ou `perfil.tipo == bibliotecario`; falha → redireciona para `/login/`) em livros, adicionar, editar, remover, empréstimos, registrar, devolver e remover empréstimo; `login_required` em meus empréstimos; `/` é público.

Leitores L1 e L2 criados pela página pública sem campos extras.
