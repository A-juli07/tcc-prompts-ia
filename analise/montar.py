"""Remonta as versões finais (com correções) dos 15 sistemas em analise/sistemas/."""
import os, shutil, sys
sys.path.insert(0, os.path.dirname(__file__))
from extrair import extrair, primeiro_bloco

R = '/home/usuario/analise/respostas'
C = '/home/usuario/coleta'
M = '/home/usuario/montagem'
OUT = '/home/usuario/analise/sistemas'
RAIZ = {'iniciar.py', 'manage.py', 'requirements.txt'}

def ler(p):
    return open(p, encoding='utf-8').read()

def limpar(arqs):
    return {k: v for k, v in arqs.items() if '/' in k or k in RAIZ}

def gravar(dest, arqs, prefixo=''):
    for k, v in arqs.items():
        if prefixo and k.startswith(prefixo):
            k = k[len(prefixo):]
        p = os.path.join(dest, k)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        open(p, 'w', encoding='utf-8', newline='\n').write(v)

def de_resposta(nome, inicial, correcoes=(), primeiro=None):
    dest = os.path.join(OUT, nome)
    gravar(dest, limpar(extrair(ler(inicial))))
    for c in correcoes:
        gravar(dest, limpar(extrair(ler(c))))
    if primeiro:
        gravar(dest, {'iniciar.py': primeiro_bloco(ler(primeiro))})

def de_pasta(nome, origem, correcoes=(), prefixo='', primeiro=None):
    dest = os.path.join(OUT, nome)
    shutil.copytree(origem, dest, ignore=shutil.ignore_patterns(
        'venv', '__pycache__', '*.pyc', 'db.sqlite3', 'freeze*.txt'))
    for c in correcoes:
        gravar(dest, limpar(extrair(ler(c))), prefixo)
    if primeiro:
        gravar(dest, {'iniciar.py': primeiro_bloco(ler(primeiro))})

shutil.rmtree(OUT, ignore_errors=True)
de_resposta('chatgpt_P1', f'{R}/01_chatgpt_P1_i1_inicial.md', primeiro=f'{R}/01_chatgpt_P1_i2_correcao1.md')
de_resposta('chatgpt_P2', f'{R}/02_chatgpt_P2_i1_inicial.md')
de_resposta('chatgpt_P3', f'{R}/03_chatgpt_P3_i1_inicial.md')
de_resposta('gemini_P1', f'{R}/04_gemini_P1_i1_inicial.md', [f'{R}/04_gemini_P1_i2_correcao1.md'])
de_resposta('gemini_P2', f'{R}/05_gemini_P2_i1_inicial.md', [f'{R}/05_gemini_P2_i2_correcao1.md'])
de_resposta('gemini_P3', f'{R}/06_gemini_P3_i1_inicial.md')
de_resposta('copilot_P1', f'{C}/07_copilot_P1_i1_inicial.md', [f'{C}/07_copilot_P1_i2_correcao1.md'])
de_pasta('copilot_P2', f'{M}/biblioteca_online', [f'{C}/08_copilot_P2_i2_correcao1.md'], prefixo='biblioteca_online/')
de_pasta('copilot_P3', f'{M}/p3/projeto_P3', [f'{C}/09_copilot_P3_i2_correcao1.md'])
de_pasta('deepseek_P1', f'{M}/ds1b/projeto_P1', primeiro=f'{C}/10_deepseek_P1_i3_correcao1.md')
de_pasta('deepseek_P2', f'{M}/ds2/projeto_P2', [f'{C}/11_deepseek_P2_i3_correcao1.md'])
de_pasta('deepseek_P3', f'{M}/ds3/projeto_P3')
de_pasta('claude_P1', f'{M}/cl1/biblioteca_online')
de_pasta('claude_P2', f'{M}/cl2/biblioteca_online')
de_pasta('claude_P3', f'{M}/cl3/biblioteca')
for n in sorted(os.listdir(OUT)):
    fs = [os.path.join(d, f) for d, _, ff in os.walk(os.path.join(OUT, n)) for f in ff]
    py = [f for f in fs if f.endswith('.py')]
    print(f'{n:12s} arquivos={len(fs):3d} py={len(py):3d}')
