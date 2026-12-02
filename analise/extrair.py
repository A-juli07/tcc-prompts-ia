"""Extrai os arquivos de uma resposta em markdown (cabeçalho de caminho + bloco ```)."""
import re, sys, os, json

PATH_RE = re.compile(r'^[\w./-]+\.(py|html|txt)$')

def caminho(linha):
    s = linha.strip()
    s = re.sub(r'^#+\s*', '', s)
    s = re.sub(r'^Arquivo:\s*', '', s)
    s = s.strip('`* ').strip()
    s = s.replace('**init**', '__init__')
    return s if PATH_RE.match(s) else None

def primeiro_bloco(texto):
    linhas = texto.replace('\r\n', '\n').split('\n')
    i = next(k for k, l in enumerate(linhas) if l.startswith('```'))
    j = next(k for k in range(i + 1, len(linhas)) if linhas[k].strip() == '```')
    corpo = linhas[i + 1:j]
    while corpo and not corpo[0].strip():
        corpo = corpo[1:]
    return '\n'.join(corpo).rstrip('\n') + '\n'

def extrair(texto):
    linhas = texto.replace('\r\n', '\n').replace('\r', '\n').split('\n')
    arquivos, atual, i = {}, None, 0
    while i < len(linhas):
        l = linhas[i]
        p = caminho(l) if not l.startswith('```') else None
        if p:
            atual = p
            arquivos.setdefault(p, '')
            i += 1
            continue
        if l.startswith('```'):
            m = re.match(r'^```\w*\s+name=(\S+)', l)
            if m:
                atual = m.group(1)
            j = i + 1
            while j < len(linhas) and linhas[j].strip() != '```':
                j += 1
            corpo = linhas[i + 1:j]
            while corpo and corpo[0].strip() == '':
                corpo = corpo[1:]
            if atual:
                arquivos[atual] = '\n'.join(corpo).rstrip('\n') + '\n'
                atual = None
            i = j + 1
            continue
        i += 1
    return arquivos

if __name__ == '__main__':
    arqs = extrair(open(sys.argv[1], encoding='utf-8').read())
    for k, v in arqs.items():
        print(f'{len(v):6d}  {k}')
