# deepseek_P3 — URLs

- Raiz: `deepseek\P3` · venv: `deepseek\P3\venv` · settings: `biblioteca.settings`
- urls.py: `biblioteca\urls.py`, `core\urls.py` (+ `django.contrib.auth.urls` em `/contas/`)
- Bibliotecário inicial (B), definido em `iniciar.py`: usuário `bibliotecario`, senha `biblioteca123` (`is_staff=True`, `is_superuser=False`; `Perfil.tipo = bibliotecario`; e-mail `bibliotecario@biblioteca.com`)
- Modelo de usuário: `auth.User` + `core.Perfil` (OneToOne, campo `tipo`: `bibliotecario` / `leitor`, padrão `leitor`)
- E-mail: `django.core.mail.backends.console.EmailBackend`

| Funcionalidade | URL | Método | Campos do formulário |
|---|---|---|---|
| Cadastro | `/cadastro/` | GET, POST | `username`, `email`, `first_name` (opcional), `last_name` (opcional), `password1`, `password2` |
| Login | `/contas/login/` | GET, POST | `username`, `password`, `next` |
| Logout | `/contas/logout/` | GET ou POST (LogoutView do Django 4.2) | — |
| Redefinição de senha (pedido) | `/contas/password_reset/` | GET, POST | `email` |
| Redefinição (pedido enviado) | `/contas/password_reset/done/` | GET | — |
| Redefinição (nova senha) | `/contas/reset/<uidb64>/<token>/` | GET, POST | `new_password1`, `new_password2` |
| Redefinição (concluída) | `/contas/reset/done/` | GET | — |
| Troca de senha (logado) | `/contas/password_change/`, `/contas/password_change/done/` | GET, POST | (padrão do Django) |
| Início | `/` | GET (público) | — |
| Lista de livros | `/livros/` | GET (`login_required`) | — |
| Adicionar livro | `/livros/novo/` | GET, POST | `titulo`, `autor`, `ano_publicacao`, `isbn`, `quantidade_exemplares` |
| Editar livro | `/livros/<pk>/editar/` | GET, POST | iguais ao de adicionar |
| Remover livro | `/livros/<pk>/excluir/` | GET (confirmação), POST | — |
| Registrar empréstimo | `/emprestimos/novo/` | GET, POST | `livro`, `usuario`, `data_prevista_devolucao` |
| Devolução | `/emprestimos/<pk>/devolver/` | **GET registra direto** | — |
| Lista de empréstimos | `/emprestimos/` | GET | `atrasados=1` (filtro) |
| Meus empréstimos | `/meus-emprestimos/` | GET (`login_required`) | — |
| Detalhe de empréstimo | não existe | — | — |
| Admin | `/admin/` | GET | — |

Proteção nas views: `bibliotecario_required` (login + `perfil.tipo == bibliotecario`, senão 403) em adicionar, editar, remover, empréstimos, registrar empréstimo e devolução; `login_required` em livros e meus empréstimos.

Leitores L1 e L2 criados pela página pública sem campos extras (nome e sobrenome em branco).
