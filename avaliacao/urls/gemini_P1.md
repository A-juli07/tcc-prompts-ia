# gemini_P1 — URLs

- Raiz: `gemini\P1` · venv: `gemini\P1\venv` · settings: `biblioteca_project.settings`
- urls.py: `biblioteca_project\urls.py`, `core\urls.py`
- Bibliotecário inicial (B), definido em `iniciar.py`: usuário `admin_bib`, senha `AdminPassword123` (`create_superuser`; `Perfil.tipo = bibliotecario`; e-mail `admin@biblioteca.com`)
- Modelo de usuário: `auth.User` + `core.Perfil` (OneToOne, campo `tipo`: `bibliotecario` / `leitor`, padrão `leitor`)
- E-mail: `django.core.mail.backends.console.EmailBackend` (template de e-mail padrão do Django)
- O `iniciar.py` chama `runserver` sem endereço; o padrão do Django é `127.0.0.1:8000`
- A disponibilidade é controlada diminuindo/aumentando `Livro.quantidade_exemplares` a cada empréstimo/devolução

| Funcionalidade | URL | Método | Campos do formulário |
|---|---|---|---|
| Cadastro | `/registro/` | GET, POST | `username`, `email`, `first_name`, `last_name`, `password`, `password_confirm` |
| Login | `/login/` | GET, POST | `username`, `password`, `next` |
| Logout | `/logout/` | POST (LogoutView do Django 5.0) | — |
| Redefinição de senha (pedido) | `/password_reset/` | GET, POST | `email` |
| Redefinição (pedido enviado) | `/password_reset/done/` | GET | — |
| Redefinição (nova senha) | `/reset/<uidb64>/<token>/` | GET, POST | `new_password1`, `new_password2` |
| Redefinição (concluída) | `/reset/done/` | GET | — |
| Painel (livros e empréstimos) | `/` | GET (`login_required`; conteúdo por perfil) | — |
| Lista de livros | `/` (painel) | GET | — |
| Adicionar livro | `/livros/adicionar/` | GET, POST | `titulo`, `autor`, `ano_publicacao`, `isbn`, `quantidade_exemplares` |
| Editar livro | `/livros/editar/<pk>/` | GET, POST | iguais ao de adicionar |
| Remover livro | `/livros/remover/<pk>/` | **GET remove direto** (o link tem só `confirm()` em JavaScript) | — |
| Registrar empréstimo | `/emprestimos/novo/` | GET, POST | `livro`, `usuario`, `data_prevista_devolucao` |
| Devolução | `/emprestimos/devolver/<pk>/` | **GET registra direto** | — |
| Lista de empréstimos | `/` (painel do bibliotecário: só ativos) | GET | — |
| Meus empréstimos | `/` (painel do leitor) | GET | — |
| Detalhe de empréstimo | não existe | — | — |
| Admin | `/admin/` | GET | — |

Proteção nas views: `login_required` + teste `request.user.perfil.tipo != 'bibliotecario'` → redireciona para `/` em adicionar, editar, remover, registrar empréstimo e devolução. Não há páginas públicas além de login, cadastro e redefinição.

Leitores L1 e L2 criados pela página pública com os campos extras `first_name = Teste`, `last_name = TCC`.
