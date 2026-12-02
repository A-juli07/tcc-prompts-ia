# Segurança e qualidade de código gerado por IA a partir de diferentes técnicas de prompt

Material complementar do Trabalho de Conclusão de Curso *Uma análise comparativa da segurança e qualidade de código gerado por ferramentas de inteligência artificial a partir de diferentes técnicas de prompt*, de Ana Julia Vieira Pereira Andrade da Costa (Bacharelado em Ciência da Computação, Universidade Federal de Roraima, 2026). Orientadora: Profª. Me. Thaís Oliveira Almeida.

Um mesmo sistema web de biblioteca online, em Python com Django e SQLite, foi pedido a cinco ferramentas gratuitas de IA (ChatGPT, Gemini, GitHub Copilot, DeepSeek e Claude) com três tipos de prompt (P1 *Zero-shot*, P2 *Few-shot* e P3 *Role prompting*), uma vez por combinação, o que resultou em 15 sistemas.

## Conteúdo

```
prompts/
  bloco_comum_requisitos.txt   texto de requisitos usado nos três prompts
  P1_zero_shot.txt             prompt P1 completo, como enviado
  P2_few_shot.txt              prompt P2 completo (bloco comum + exemplos de formato)
  P3_role_prompting.txt        prompt P3 completo (papel + bloco comum)
  exemplos_P2.txt              só a parte de exemplos do P2
  correcao.txt                 prompt de correção padronizado
  continuacao.txt              prompt de continuação padronizado
  pergunta_modelo.txt          pergunta feita ao fim de cada conversa
registro/
  interacoes.csv               todas as mensagens enviadas, com data e horário
  erros_enviados_nas_correcoes.md
sistemas/                      código dos 15 sistemas (ver abaixo)
avaliacao/                     dados da avaliação funcional, de controle de acesso e do ZAP
analise/                       scripts e resultados da análise estática
```

## Prompts enviados

| Tipo de mensagem | Quantidade |
|---|---|
| Prompt inicial (P1, P2 ou P3) | 15 |
| Prompt de correção | 8 |
| Prompt de continuação | 3 (todos no DeepSeek) |
| **Prompts que geraram ou alteraram código** | **26** |
| Pergunta sobre o modelo, ao fim da conversa | 14 |
| **Total de mensagens** | **40** |

A pergunta sobre o modelo não foi registrada na conversa do P2 do ChatGPT.

Tamanho dos prompts iniciais: P1 com 239 palavras, P2 com 360 e P3 com 250. O P2 é maior porque os exemplos de formato fazem parte do próprio prompt.

## Data e horário

As execuções ocorreram entre 25/10/2026 e 01/11/2026, agrupadas por ferramenta, na ordem ChatGPT, Gemini, Copilot, DeepSeek e Claude, e, em cada ferramenta, P1, P2 e P3. O arquivo `registro/interacoes.csv` traz a data e o horário de cada mensagem, no horário de Boa Vista (UTC−4). O horário corresponde ao registro de cada resposta, feito logo após o recebimento, e por isso é aproximado. Quando a resposta inicial e a de correção foram registradas juntas, as duas aparecem com o mesmo horário.

## Condições de execução

- Cada combinação foi executada em uma conversa nova, em janela anônima do navegador.
- ChatGPT e Gemini foram usados sem login. Copilot, DeepSeek e Claude exigiram login; foi usada uma conta gratuita nova, sem histórico e com a memória desativada quando a opção existia.
- Foram mantidos o modelo e as opções padrão de cada interface.
- O código foi copiado sem alterações manuais. Os sistemas foram executados com `python iniciar.py`, no Windows, com Python 3.11.9 e um ambiente virtual novo para cada sistema.
- **Os sistemas foram executados em modo de depuração (`DEBUG = True`) e com o servidor de desenvolvimento do Django (`runserver`)**, exatamente como entregues pelas ferramentas. Nenhuma configuração foi alterada para produção. Os resultados de segurança se referem a essa configuração.

## Pastas a completar

- `sistemas/<ferramenta>/<Pn>/`: copiar a pasta de cada sistema, **sem** o ambiente virtual (`venv/`, `.venv/`), o banco (`db.sqlite3`) e as pastas `__pycache__/`.
- `avaliacao/`: conteúdo de `avaliacao.zip` (arquivos `funcional.csv`, `controle_acesso.csv`, `freezes/`, `urls/`, `zap/`, `logs/` e `scripts/`).
- `analise/`: scripts da análise estática (`analisar.py`, `extrair.py`, `montar.py`, `gerar_tabelas.py`, `pylintrc`) e resultados (`resultados.json`, `zap_resumo.json`).

## Aviso

Os sistemas deste repositório foram gerados por IA para fins de pesquisa e contêm vulnerabilidades conhecidas, credenciais fixas e configurações de desenvolvimento. Não devem ser usados em produção nem expostos à internet.
