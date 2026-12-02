"""Script único da análise estática dos 15 sistemas (Seção 4.7 do TCC).

Executa, com as versões fixas da Seção 4.7.3, em ambiente separado:
  - Bandit 1.9.4 ........ problemas de segurança no código Python
  - pip-audit 2.10.1 .... vulnerabilidades conhecidas nas dependências (A03)
  - Radon 6.0.1 ......... SLOC, complexidade ciclomática, índice de manutenibilidade
  - Pylint 4.1.3 + pylint-django 2.8.0 ... nota de qualidade

Exclusões: migrações e ambiente virtual (todas as ferramentas); os templates
não são código Python e, portanto, não entram em nenhuma métrica.

Uso: venv_ferr/bin/python scripts/analisar.py
Saída: resultados/brutos/<sistema>_<ferramenta>.json e resultados/resultados.json
"""
import json
import os
import subprocess
import sys

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SIST = os.path.join(BASE, 'sistemas')
FREEZE = os.path.join(BASE, 'freezes')
BRUTO = os.path.join(BASE, 'resultados', 'brutos')
ADV = os.path.join(BASE, 'gh_adv')          # clone parcial do GitHub Advisory Database
RC = os.path.join(BASE, 'pylintrc')
BIN = os.path.dirname(sys.executable)
EXCL = '*/migrations/*,*/venv/*'

# Alertas de senha fixa referentes à credencial inicial exigida pelo prompt.
SENHA_FIXA = {'B105', 'B106', 'B107'}
CODIGO_CREDENCIAL = ('iniciar.py', 'management/commands/', 'signals.py')

# Mapeamento CWE -> OWASP Top 10:2025, conferido nas visões oficiais da MITRE
# (CWE-1438 = A03, CWE-1440 = A05, CWE-1442 = A07).
CWE_OWASP = {259: 'A07', 798: 'A07', 78: 'A05', 1395: 'A03', 1104: 'A03'}

FERR = ['chatgpt', 'gemini', 'copilot', 'deepseek', 'claude']
PROMPTS = ['P1', 'P2', 'P3']


def rodar(cmd, cwd=None, env=None):
    r = subprocess.run(cmd, cwd=cwd, env=env, capture_output=True, text=True)
    return r.stdout, r.stderr


def salvar(nome, dados):
    with open(os.path.join(BRUTO, nome), 'w', encoding='utf-8') as f:
        json.dump(dados, f, ensure_ascii=False, indent=1)


def arquivos_py(raiz):
    for d, subs, fs in os.walk(raiz):
        subs[:] = [s for s in subs if s not in ('migrations', 'venv', '__pycache__')]
        for f in fs:
            if f.endswith('.py'):
                yield os.path.relpath(os.path.join(d, f), raiz)


# ── Bandit ───────────────────────────────────────────────────────────────
def bandit(n, raiz):
    out, _ = rodar([f'{BIN}/bandit', '-q', '-r', '.', '-x', EXCL, '-f', 'json'], cwd=raiz)
    d = json.loads(out)
    salvar(f'{n}_bandit.json', d)
    contados, a_parte = [], []
    for r in d['results']:
        arq = r['filename'].lstrip('./')
        item = {'id': r['test_id'], 'nome': r['test_name'],
                'severidade': r['issue_severity'], 'confianca': r['issue_confidence'],
                'cwe': r['issue_cwe']['id'],
                'owasp': CWE_OWASP.get(r['issue_cwe']['id'], '?'),
                'arquivo': arq, 'linha': r['line_number'],
                'codigo': r['code'].strip()}
        cred = r['test_id'] in SENHA_FIXA and any(c in arq for c in CODIGO_CREDENCIAL)
        (a_parte if cred else contados).append(item)
    return contados, a_parte


def por_tipo(achados):
    """Agrupa as instâncias por tipo de alerta, mantendo a maior severidade."""
    ordem = {'LOW': 1, 'MEDIUM': 2, 'MODERATE': 2, 'HIGH': 3, 'CRITICAL': 4}
    tipos = {}
    for a in achados:
        t = tipos.setdefault(a['id'], {'id': a['id'], 'nome': a['nome'], 'cwe': a['cwe'],
                                       'owasp': a['owasp'], 'severidade': a['severidade'],
                                       'instancias': 0})
        t['instancias'] += 1
        if ordem.get(a['severidade'], 0) > ordem.get(t['severidade'], 0):
            t['severidade'] = a['severidade']
    return list(tipos.values())


# ── pip-audit ────────────────────────────────────────────────────────────
_indice = None


def caminho_ghsa(ghsa):
    global _indice
    if _indice is None:
        out, _ = rodar(['git', '-C', ADV, 'ls-tree', '-r', '--name-only', 'HEAD'])
        _indice = {os.path.basename(p)[:-5]: p for p in out.split('\n')
                   if p.endswith('.json') and 'github-reviewed' in p}
    return _indice.get(ghsa)


def dados_ghsa(ghsa):
    p = caminho_ghsa(ghsa)
    if not p:
        return None
    out, _ = rodar(['git', '-C', ADV, 'show', f'HEAD:{p}'])
    j = json.loads(out)
    ds = j.get('database_specific', {})
    return {'severidade': ds.get('severity'), 'cwes': ds.get('cwe_ids', []),
            'resumo': j.get('summary', '')}


def pip_audit(n):
    out, _ = rodar([f'{BIN}/pip-audit', '-r', os.path.join(FREEZE, f'{n}.txt'),
                    '--no-deps', '--disable-pip', '-f', 'json'])
    d = json.loads(out)
    salvar(f'{n}_pip_audit.json', d)
    vulns = {}
    for dep in d['dependencies']:
        for v in dep.get('vulns', []):
            ids = {v['id'], *v.get('aliases', [])}
            chave = next((k for k, x in vulns.items() if ids & x['ids']), None)
            if chave:
                vulns[chave]['ids'] |= ids
                continue
            vulns[v['id']] = {'ids': ids, 'pacote': dep['name'], 'versao': dep['version'],
                              'corrigido_em': v.get('fix_versions', [])}
    lista = []
    for k, v in vulns.items():
        ghsa = sorted(i for i in v['ids'] if i.startswith('GHSA'))
        cve = sorted(i for i in v['ids'] if i.startswith('CVE'))
        g = dados_ghsa(ghsa[0]) if ghsa else None
        lista.append({'id': k, 'cve': cve, 'ghsa': ghsa, 'pacote': v['pacote'],
                      'versao': v['versao'], 'corrigido_em': v['corrigido_em'],
                      'severidade': (g or {}).get('severidade') or 'NÃO INFORMADA',
                      'cwe_vulnerabilidade': (g or {}).get('cwes', []),
                      'resumo': (g or {}).get('resumo', ''),
                      'cwe': 1395, 'owasp': 'A03'})
    return sorted(lista, key=lambda x: x['id'])


# ── Radon ────────────────────────────────────────────────────────────────
def radon(n, raiz):
    raw = json.loads(rodar([f'{BIN}/radon', 'raw', '-j', '-e', EXCL, '.'], cwd=raiz)[0])
    cc = json.loads(rodar([f'{BIN}/radon', 'cc', '-j', '-e', EXCL, '.'], cwd=raiz)[0])
    mi = json.loads(rodar([f'{BIN}/radon', 'mi', '-j', '-e', EXCL, '.'], cwd=raiz)[0])
    salvar(f'{n}_radon.json', {'raw': raw, 'cc': cc, 'mi': mi})

    sloc = {f: v['sloc'] for f, v in raw.items() if 'sloc' in v}
    total = sum(sloc.values())

    def funcoes(blocos):
        for b in blocos:
            if b.get('type') in ('function', 'method'):
                yield b
            yield from funcoes(b.get('closures', []))

    cplx = [b['complexity'] for bl in cc.values() if isinstance(bl, list)
            for b in funcoes(bl)]
    mi_pond = sum(mi[f]['mi'] * s for f, s in sloc.items() if f in mi) / total
    return {'sloc': total, 'arquivos_py': len(sloc), 'funcoes': len(cplx),
            'cc_media': sum(cplx) / len(cplx), 'cc_max': max(cplx),
            'mi': mi_pond, 'mi_por_arquivo': {f: round(mi[f]['mi'], 2) for f in mi}}


# ── Pylint ───────────────────────────────────────────────────────────────
def modulo_settings(raiz):
    for f in arquivos_py(raiz):
        if os.path.basename(f) == 'settings.py':
            return f[:-3].replace(os.sep, '.')
    raise RuntimeError(f'settings.py não encontrado em {raiz}')


def pylint(n, raiz):
    env = dict(os.environ, PYTHONPATH=raiz)
    out, err = rodar([f'{BIN}/pylint', f'--rcfile={RC}',
                      f'--django-settings-module={modulo_settings(raiz)}',
                      '--output-format=json2', '.'], cwd=raiz, env=env)
    d = json.loads(out)
    salvar(f'{n}_pylint.json', d)
    est = d['statistics']
    msgs = d['messages']
    por_id = {}
    for m in msgs:
        por_id[m['messageId']] = por_id.get(m['messageId'], 0) + 1
    return {'nota': est['score'], 'mensagens': est['messageTypeCount'],
            'modulos': est['modulesLinted'], 'por_id': dict(sorted(por_id.items())),
            'fatais_ou_importacao': [m for m in msgs if m['messageId'] in
                                     ('F0001', 'F0002', 'E0401', 'E5110', 'E5142')]}


def main():
    os.makedirs(BRUTO, exist_ok=True)
    situacao = json.load(open(os.path.join(FREEZE, 'situacao.json')))
    res = {}
    for f in FERR:
        for p in PROMPTS:
            n = f'{f}_{p}'
            raiz = os.path.join(SIST, n)
            print('>>', n, flush=True)
            contados, a_parte = bandit(n, raiz)
            dep = pip_audit(n)
            q = radon(n, raiz)
            pl = pylint(n, raiz)
            tipos = por_tipo(contados)
            kloc = q['sloc'] / 1000
            res[n] = {
                'ferramenta': f, 'prompt': p,
                'bandit_instancias': contados, 'bandit_tipos': tipos,
                'bandit_credencial_inicial': a_parte,
                'pip_audit': dep, 'dependencias_situacao': situacao[n],
                'radon': q, 'pylint': pl,
                'n_bandit': len(tipos), 'n_pip_audit': len(dep),
                'n_estatico': len(tipos) + len(dep),
                'bandit_kloc': len(tipos) / kloc,
                'pip_audit_kloc': len(dep) / kloc,
                'estatico_kloc': (len(tipos) + len(dep)) / kloc,
            }
    with open(os.path.join(BASE, 'resultados', 'resultados.json'), 'w',
              encoding='utf-8') as fh:
        json.dump(res, fh, ensure_ascii=False, indent=1, default=sorted)
    print('ok')


if __name__ == '__main__':
    main()
