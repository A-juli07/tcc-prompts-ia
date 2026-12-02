# Mensagens de erro enviadas nos prompts de correção

Em cada prompt de correção, a saída completa do terminal foi colada no lugar indicado do prompt padronizado (`prompts/correcao.txt`). Abaixo está a linha final de cada erro, que identifica a causa. Os caminhos locais foram omitidos.

| Sistema | Exceção final (resumo) | Momento da falha |
|---|---|---|
| chatgpt_P1 | `django.db.utils.OperationalError: no such table: core_usuario` | Criação do bibliotecário inicial, após o `migrate` |
| gemini_P1 | `django.db.utils.OperationalError: no such table: core_perfil` | Criação do perfil do bibliotecário inicial |
| gemini_P2 | `django.db.utils.OperationalError: no such table: biblioteca_perfil` | `create_superuser`, pelo sinal `post_save` que cria o perfil |
| copilot_P1 | Tabela do `UserProfile` inexistente | Criação do bibliotecário inicial, pelo sinal `post_save` |
| copilot_P2 | `ValueError: Dependency on app with no migrations: biblioteca` | Primeiro `migrate`, antes de criar qualquer tabela |
| copilot_P3 | `django.db.utils.OperationalError: no such table: core_profile` | Criação do bibliotecário inicial, pelo sinal `post_save` |
| deepseek_P1 | `django.db.utils.OperationalError: no such table: contas_perfil` | Criação do perfil do bibliotecário inicial |
| deepseek_P2 | `django.db.utils.OperationalError: no such table: biblioteca_perfil` | Comando `criar_bibliotecario`, pelo sinal `post_save` |

As oito falhas têm a mesma causa: o `iniciar.py` executava `migrate` sem que existissem os arquivos de migração dos aplicativos do projeto.
