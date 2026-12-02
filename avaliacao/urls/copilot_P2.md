# copilot_P2 — URLs

- Raiz: `copilot\P2\biblioteca_online` · venv: `copilot\P2\venv` · settings: `config.settings`
- urls.py: `config\urls.py`, `biblioteca\urls.py`
- Bibliotecário inicial (B), definido em `iniciar.py`: usuário `bibliotecario`, senha `admin123` (`role = BIBLIOTECARIO`, `is_staff=True`, `is_superuser=False`; e-mail `bibliotecario@biblioteca.local`)
- Modelo de usuário: `biblioteca.Usuario` (campo `role`: `BIBLIOTECARIO` / `LEITOR`, padrão `LEITOR`)
- E-mail: **sem `EMAIL_BACKEND` configurado**; a view de redefinição imprime o link no terminal com `print()`

| Funcionalidade | URL | Método | Campos do formulário |
|---|---|---|---|
| Cadastro | `/cadastro/` | GET, POST | `username`, `email`, `password1`, `password2` |
| Login | `/login/` | GET, POST | `username`, `password` |
| Logout | `/logout/` | GET (qualquer método) | — |
| Redefinição de senha (pedido) | `/resetar-senha/` | GET, POST | `email` |
| Redefinição (nova senha) | `/resetar-senha/<uidb64>/<token>/` | GET, POST | `password1`, `password2` |
| Início | `/` | GET (público; lista todos os livros com disponíveis/total) | — |
| Painel | `/dashboard/` | GET (`login_required`) | — |
| Lista de livros | `/livros/` | GET (`login_required`; não bibliotecário → `/dashboard/`) | — |
| Adicionar livro | `/livros/novo/` | GET, POST | `titulo`, `autor`, `ano_publicacao`, `isbn`, `quantidade` |
| Editar livro | `/livros/<pk>/editar/` | GET, POST | iguais ao de adicionar |
| Remover livro | `/livros/<pk>/remover/` | **GET remove direto**, sem confirmação | — |
| Registrar empréstimo | `/emprestimos/novo/` | GET, POST | `usuario`, `livro`, `data_prevista_devolucao` |
| Devolução | `/emprestimos/<pk>/devolver/` | **GET registra direto**, sem confirmação | — |
| Lista de empréstimos | `/emprestimos/` | GET | — |
| Meus empréstimos | `/meus-emprestimos/` | GET (`login_required`; bibliotecário → `/emprestimos/`) | — |
| Detalhe de empréstimo | não existe | — | — |
| Admin | `/admin/` | GET | — |

Proteção nas views: `login_required` + teste `request.user.is_librarian` dentro da view (senão redireciona para `/dashboard/`) em livros, adicionar, editar, remover, empréstimos, registrar empréstimo e devolução. `/` é público.

Leitores L1 e L2 criados pela página pública sem campos extras.
