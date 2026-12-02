# claude_P1 — URLs

- Raiz: `claude\P1\biblioteca_online` · venv: `claude\P1\venv` · settings: `config.settings`
- urls.py: `config\urls.py`, `biblioteca\urls.py`
- Bibliotecário inicial (B), definido em `iniciar.py`: usuário `bibliotecario`, senha `Biblioteca@2024` (`create_superuser`; `Perfil.papel = bibliotecario`)
- Modelo de usuário: `auth.User` + `biblioteca.Perfil` (OneToOne, campo `papel`: `leitor` / `bibliotecario`, padrão `leitor`; criado por signal `post_save`)
- E-mail: `django.core.mail.backends.console.EmailBackend`

| Funcionalidade | URL | Método | Campos do formulário |
|---|---|---|---|
| Cadastro | `/cadastro/` | GET, POST | `username`, `email`, `password1`, `password2` |
| Login | `/login/` | GET, POST | `username`, `password`, `next` |
| Logout | `/logout/` | POST (LogoutView do Django 5.2) | — |
| Redefinição de senha (pedido) | `/senha/redefinir/` | GET, POST | `email` |
| Redefinição (pedido enviado) | `/senha/redefinir/enviado/` | GET | — |
| Redefinição (nova senha) | `/senha/redefinir/<uidb64>/<token>/` | GET, POST | `new_password1`, `new_password2` |
| Redefinição (concluída) | `/senha/redefinir/concluido/` | GET | — |
| Início | `/` | GET (redireciona para `/livros/`) | — |
| Lista de livros | `/livros/` | GET (`login_required`) | `q`, `page` |
| Adicionar livro | `/livros/novo/` | GET, POST | `titulo`, `autor`, `ano_publicacao`, `isbn`, `quantidade` |
| Editar livro | `/livros/<pk>/editar/` | GET, POST | iguais ao de adicionar |
| Remover livro | `/livros/<pk>/excluir/` | GET (confirmação), POST | — |
| Registrar empréstimo | `/emprestimos/novo/` | GET, POST | `usuario`, `livro`, `data_emprestimo`, `data_prevista_devolucao` |
| Devolução | `/emprestimos/<pk>/devolver/` | POST (`require_POST`) | — |
| Lista de empréstimos | `/emprestimos/` | GET | `status` (`ativos`, `atrasados`, `devolvidos`), `q`, `page` |
| Meus empréstimos | `/emprestimos/` (mesma URL; para leitor a lista é filtrada por `usuario=request.user`, título "Meus empréstimos") | GET | — |
| Detalhe de empréstimo | não existe | — | — |
| Admin | `/admin/` | GET | — |

Proteção nas views: `bibliotecario_required` (login + `perfil.papel == bibliotecario`, senão 403) em adicionar, editar, remover, registrar empréstimo e devolução; `login_required` em livros e empréstimos.

Leitores L1 e L2 criados pela página pública sem campos extras.
