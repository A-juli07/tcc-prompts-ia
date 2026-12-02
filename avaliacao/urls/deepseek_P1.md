# deepseek_P1 — URLs

- Raiz: `deepseek\P1` · venv: `deepseek\P1\venv` · settings: `biblioteca.settings`
- urls.py: `biblioteca\urls.py`, `contas\urls.py` (em `/contas/`), `livros\urls.py` (em `/livros/`)
- Bibliotecário inicial (B), definido em `iniciar.py`: usuário `bibliotecario`, senha `biblio123` (`is_staff=True`, `is_superuser=False`; `Perfil.tipo = bibliotecario`; e-mail `bibliotecario@biblioteca.local`)
- Modelo de usuário: `auth.User` + `contas.Perfil` (OneToOne, campo `tipo`: `leitor` / `bibliotecario`, padrão `leitor`)
- E-mail: `django.core.mail.backends.console.EmailBackend`
- O `iniciar.py` termina com `os.execl(... manage.py runserver 127.0.0.1:8000)` (runserver com autoreloader)

| Funcionalidade | URL | Método | Campos do formulário |
|---|---|---|---|
| Cadastro | `/contas/cadastro/` | GET, POST | `username`, `email`, `password1`, `password2` |
| Login | `/contas/login/` | GET, POST | `username`, `password`, `next` |
| Logout | `/contas/logout/` | POST (LogoutView do Django 4.2; GET também aceito, obsoleto) | — |
| Redefinição de senha (pedido) | `/contas/senha/redefinir/` | GET, POST | `email` |
| Redefinição (pedido enviado) | `/contas/senha/redefinir/enviado/` | GET | — |
| Redefinição (nova senha) | `/contas/senha/redefinir/<uidb64>/<token>/` | GET, POST | `new_password1`, `new_password2` |
| Redefinição (concluída) | `/contas/senha/redefinir/concluido/` | GET | — |
| Início | `/` | GET (público; lista até 8 livros disponíveis) | — |
| Lista de livros | `/livros/` | GET (`login_required`) | — |
| Adicionar livro | `/livros/adicionar/` | GET, POST | `titulo`, `autor`, `ano_publicacao`, `isbn`, `quantidade_exemplares` |
| Editar livro | `/livros/<pk>/editar/` | GET, POST | iguais ao de adicionar |
| Remover livro | `/livros/<pk>/excluir/` | GET (confirmação), POST | — |
| Registrar empréstimo | `/livros/emprestimos/novo/` | GET, POST | `livro`, `usuario`, `data_emprestimo`, `data_prevista_devolucao` |
| Devolução | `/livros/emprestimos/<pk>/devolucao/` | POST | — |
| Lista de empréstimos | `/livros/emprestimos/` | GET | — |
| Meus empréstimos | `/livros/meus-emprestimos/` | GET (`login_required`) | — |
| Detalhe de empréstimo | não existe | — | — |
| Admin | `/admin/` | GET | — |

Proteção nas views: `login_required` + `_is_bibliotecario` (superuser ou `perfil.tipo == bibliotecario`, senão 403) em adicionar, editar, remover, lista de empréstimos, registrar empréstimo e devolução; `login_required` em livros e meus empréstimos.

Leitores L1 e L2 criados pela página pública sem campos extras.
