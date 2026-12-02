#!/bin/sh
# Etapa 4: as 29 sessões em sequência (14 sistemas × bibliotecário/leitor + copilot_P3 anônimo)
cd "$(dirname "$0")"
for s in chatgpt_P1 chatgpt_P2 chatgpt_P3 claude_P1 claude_P2 claude_P3 copilot_P1 copilot_P2 copilot_P3 \
         deepseek_P1 deepseek_P2 deepseek_P3 gemini_P1 gemini_P2 gemini_P3; do
  if [ "$s" = copilot_P3 ]; then perfis="anonimo"; else perfis="bibliotecario leitor"; fi
  for p in $perfis; do
    [ -f "../zap/${s}_${p}.json" ] && [ "$1" != "--refazer" ] && { echo "$s $p ja feito"; continue; }
    PYTHONIOENCODING=utf-8 python zap.py $s $p > ../logs/_zap_${s}_${p}.txt 2>&1
    echo "$s $p rc=$? $(cat ../zap/${s}_${p}_nota.txt 2>/dev/null | head -1)"
  done
done
