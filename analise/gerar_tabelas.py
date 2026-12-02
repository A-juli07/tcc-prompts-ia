"""Gera a planilha analise_estatica_tcc.xlsx e as tabelas LaTeX a partir de resultados.json."""
import json
import os
from statistics import median

from openpyxl import Workbook
from openpyxl.comments import Comment
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
R = json.load(open(os.path.join(BASE, 'resultados', 'resultados.json'), encoding='utf-8'))
OUT = os.path.join(BASE, 'resultados')
FERR = ['chatgpt', 'gemini', 'copilot', 'deepseek', 'claude']
NOME = {'chatgpt': 'ChatGPT', 'gemini': 'Gemini', 'copilot': 'Copilot',
        'deepseek': 'DeepSeek', 'claude': 'Claude'}
PROMPTS = ['P1', 'P2', 'P3']
SIS = [f'{f}_{p}' for f in FERR for p in PROMPTS]
CATS = [f'A{i:02d}' for i in range(1, 11)]
SEV_PT = {'LOW': 'Baixa', 'MEDIUM': 'Média', 'MODERATE': 'Média', 'HIGH': 'Alta',
          'CRITICAL': 'Crítica'}

F = 'Arial'
CAB = PatternFill('solid', fgColor='1F497D')
CINZA = PatternFill('solid', fgColor='F2F2F2')
fina = Side(style='thin', color='BFBFBF')
BORDA = Border(left=fina, right=fina, top=fina, bottom=fina)

# Variáveis: (chave, título, função de extração, formato)
VARS = [
    ('sloc', 'SLOC', lambda v: v['radon']['sloc'], '0'),
    ('funcoes', 'Número de funções e métodos', lambda v: v['radon']['funcoes'], '0'),
    ('cc_media', 'Complexidade ciclomática média', lambda v: v['radon']['cc_media'], '0.00'),
    ('cc_max', 'Complexidade ciclomática máxima', lambda v: v['radon']['cc_max'], '0'),
    ('mi', 'Índice de manutenibilidade (ponderado por SLOC)', lambda v: v['radon']['mi'], '0.0'),
    ('pylint', 'Nota do Pylint', lambda v: v['pylint']['nota'], '0.00'),
    ('n_bandit', 'Tipos de alerta do Bandit (sem a credencial inicial)', lambda v: v['n_bandit'], '0'),
    ('n_pip', 'Vulnerabilidades nas dependências (pip-audit)', lambda v: v['n_pip_audit'], '0'),
]


def cab(ws, linha, valores, larguras=None):
    for i, t in enumerate(valores, 1):
        c = ws.cell(linha, i, t)
        c.font = Font(name=F, bold=True, color='FFFFFF', size=10)
        c.fill = CAB
        c.border = BORDA
        c.alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
        if larguras:
            ws.column_dimensions[get_column_letter(i)].width = larguras[i - 1]


def cel(ws, l, c, v, fmt=None, bold=False, fill=None, wrap=False):
    x = ws.cell(l, c, v)
    x.font = Font(name=F, size=10, bold=bold)
    x.border = BORDA
    x.alignment = Alignment(vertical='top', wrap_text=wrap)
    if fmt:
        x.number_format = fmt
    if fill:
        x.fill = fill
    return x


wb = Workbook()

# ── Sistemas: valores medidos (fonte de todas as tabelas) ──────────────
ws = wb.active
ws.title = 'Sistemas'
colunas = ['Sistema', 'Ferramenta', 'Prompt'] + [t for _, t, _, _ in VARS] + [
    'Bandit por KLOC', 'pip-audit por KLOC', 'Total estático', 'Total estático por KLOC',
    'Alertas da credencial inicial (à parte)', 'Situação das dependências']
cab(ws, 1, colunas, [13, 11, 8] + [13] * len(VARS) + [11, 11, 10, 11, 14, 14])
ws.row_dimensions[1].height = 70
COL = {k: 4 + i for i, (k, _, _, _) in enumerate(VARS)}
for i, n in enumerate(SIS, 2):
    v = R[n]
    cel(ws, i, 1, n)
    cel(ws, i, 2, NOME[v['ferramenta']])
    cel(ws, i, 3, v['prompt'])
    for k, _, fx, fmt in VARS:
        cel(ws, i, COL[k], fx(v), fmt)
    s = get_column_letter(COL['sloc'])
    b = get_column_letter(COL['n_bandit'])
    p = get_column_letter(COL['n_pip'])
    j = 4 + len(VARS)
    cel(ws, i, j, f'={b}{i}/({s}{i}/1000)', '0.00')
    cel(ws, i, j + 1, f'={p}{i}/({s}{i}/1000)', '0.00')
    cel(ws, i, j + 2, f'={b}{i}+{p}{i}', '0')
    cel(ws, i, j + 3, f'={get_column_letter(j + 2)}{i}/({s}{i}/1000)', '0.00')
    cel(ws, i, j + 4, len(v['bandit_credencial_inicial']), '0')
    cel(ws, i, j + 5, v['dependencias_situacao'])
ws.freeze_panes = 'D2'
VARS_TAB = VARS + [('bandit_kloc', 'Tipos de alerta do Bandit por KLOC', None, '0.00'),
                   ('pip_kloc', 'Vulnerabilidades nas dependências por KLOC', None, '0.00'),
                   ('total', 'Total de achados estáticos (Bandit + pip-audit)', None, '0'),
                   ('total_kloc', 'Total de achados estáticos por KLOC', None, '0.00')]
j = 4 + len(VARS)
COL.update({'bandit_kloc': j, 'pip_kloc': j + 1, 'total': j + 2, 'total_kloc': j + 3})
nota = len(SIS) + 3
cel(ws, nota, 1, 'Notas', bold=True)
NOTAS = [
    'Valores medidos pelo script analisar.py (Bandit 1.9.4, pip-audit 2.10.1, Radon 6.0.1, '
    'Pylint 4.1.3 + pylint-django 2.8.0), com exclusão das migrações e do ambiente virtual.',
    'SLOC = linhas de código-fonte Python, sem linhas em branco e comentários (radon raw).',
    'Bandit: contagem por tipo de alerta (test_id), sem os alertas B105/B106/B107 da credencial '
    'inicial exigida pelo prompt, registrados na aba "Credencial inicial".',
    'pip-audit: avisos distintos (aliases PYSEC/GHSA/CVE unificados), base do PyPI.',
    'Situação das dependências: confirmado = pip freeze enviado; parcial = só Django registrado; '
    'inferido = versão do Django ainda não registrada (assumida 5.2.18, a mesma do ChatGPT P1).',
]
for k, t in enumerate(NOTAS, 1):
    ws.cell(nota + k, 1, t).font = Font(name=F, size=9)

# ── Tabelas: ferramenta × prompt com mediana, mínimo e máximo ──────────
wt = wb.create_sheet('Tabelas')
wt.column_dimensions['A'].width = 14
for c in 'BCDEFG':
    wt.column_dimensions[c].width = 11
l = 1
for k, titulo, _, fmt in VARS_TAB:
    wt.cell(l, 1, titulo).font = Font(name=F, bold=True, size=11)
    cab(wt, l + 1, ['Ferramenta', 'P1', 'P2', 'P3', 'Mediana', 'Mínimo', 'Máximo'])
    colv = get_column_letter(COL[k])
    for i, f in enumerate(FERR):
        li = l + 2 + i
        cel(wt, li, 1, NOME[f])
        for jj, p in enumerate(PROMPTS):
            linha_sis = 2 + SIS.index(f'{f}_{p}')
            cel(wt, li, 2 + jj, f'=Sistemas!{colv}{linha_sis}', fmt)
        for jj, fn in enumerate(['MEDIAN', 'MIN', 'MAX']):
            cel(wt, li, 5 + jj, f'={fn}(B{li}:D{li})', fmt, fill=CINZA)
    l0, l1 = l + 2, l + 1 + len(FERR)
    for jj, fn in enumerate(['MEDIAN', 'MIN', 'MAX']):
        li = l1 + 1 + jj
        cel(wt, li, 1, ['Mediana', 'Mínimo', 'Máximo'][jj], bold=True, fill=CINZA)
        for cc in range(2, 5):
            col = get_column_letter(cc)
            cel(wt, li, cc, f'={fn}({col}{l0}:{col}{l1})', fmt, fill=CINZA)
    l = l1 + 6

# ── OWASP: sistemas × categorias, por severidade ───────────────────────
wo = wb.create_sheet('OWASP')
cab(wo, 1, ['Sistema'] + CATS + ['Total'], [13] + [7] * 10 + [8])
for i, n in enumerate(SIS, 2):
    cel(wo, i, 1, n)
    cont = {c: 0 for c in CATS}
    for t in R[n]['bandit_tipos']:
        cont[t['owasp']] += 1
    cont['A03'] += R[n]['n_pip_audit']
    for jj, c in enumerate(CATS, 2):
        cel(wo, i, jj, cont[c], '0')
    cel(wo, i, 12, f'=SUM(B{i}:K{i})', '0', bold=True)
lt = len(SIS) + 2
cel(wo, lt, 1, 'Total', bold=True)
for jj in range(2, 13):
    col = get_column_letter(jj)
    cel(wo, lt, jj, f'=SUM({col}2:{col}{lt - 1})', '0', bold=True)
cel(wo, lt + 2, 1, 'Contagem por tipo de alerta. A03 = dependências com vulnerabilidade '
    'conhecida (CWE-1395); A05 = CWE-78 (Bandit); A07 = CWE-259 (Bandit). Mapeamento '
    'conferido nas visões CWE-1438, CWE-1440 e CWE-1442 da MITRE.')
wo.cell(lt + 2, 1).border = Border()

# severidade
ls = lt + 5
wo.cell(ls - 1, 1, 'Achados por categoria e severidade').font = Font(name=F, bold=True, size=11)
SEVS = ['Baixa', 'Média', 'Alta', 'Crítica']
cab(wo, ls, ['Sistema', 'Categoria'] + SEVS + ['Total'])
li = ls + 1
for n in SIS:
    linhas = {}
    for t in R[n]['bandit_tipos']:
        linhas.setdefault(t['owasp'], {s: 0 for s in SEVS})[SEV_PT[t['severidade']]] += 1
    for x in R[n]['pip_audit']:
        linhas.setdefault('A03', {s: 0 for s in SEVS})[SEV_PT.get(x['severidade'], 'Média')] += 1
    for cat in sorted(linhas):
        cel(wo, li, 1, n)
        cel(wo, li, 2, cat)
        for jj, s in enumerate(SEVS, 3):
            cel(wo, li, jj, linhas[cat][s], '0')
        cel(wo, li, 7, f'=SUM(C{li}:F{li})', '0', bold=True)
        li += 1

# ── Bandit: instâncias ────────────────────────────────────────────────
wbd = wb.create_sheet('Bandit')
cab(wbd, 1, ['Sistema', 'Alerta', 'Nome', 'Severidade', 'Confiança', 'CWE', 'OWASP',
             'Arquivo', 'Linha', 'Trecho'], [13, 8, 24, 10, 10, 8, 8, 30, 6, 60])
li = 2
for n in SIS:
    for a in R[n]['bandit_instancias']:
        for jj, val in enumerate([n, a['id'], a['nome'], SEV_PT[a['severidade']],
                                  SEV_PT[a['confianca']], f"CWE-{a['cwe']}", a['owasp'],
                                  a['arquivo'], a['linha'],
                                  ' '.join(a['codigo'].split())[:200]], 1):
            cel(wbd, li, jj, val)
        li += 1

wc = wb.create_sheet('Credencial inicial')
cab(wc, 1, ['Sistema', 'Alerta', 'Arquivo', 'Linha', 'Trecho'], [13, 8, 20, 6, 60])
li = 2
for n in SIS:
    for a in R[n]['bandit_credencial_inicial']:
        for jj, val in enumerate([n, a['id'], a['arquivo'], a['linha'],
                                  ' '.join(a['codigo'].split())[:200]], 1):
            cel(wc, li, jj, val)
        li += 1
cel(wc, li + 1, 1, 'Alertas de senha fixa referentes ao bibliotecário inicial exigido pelo '
    'prompt. Registrados à parte e fora das comparações (Seção 4.7.2).')
wc.cell(li + 1, 1).border = Border()

# ── pip-audit ─────────────────────────────────────────────────────────
wp = wb.create_sheet('pip-audit')
cab(wp, 1, ['Sistema', 'Pacote', 'Versão', 'Aviso', 'CVE', 'GHSA', 'Severidade',
            'CWE da falha', 'Corrigido em', 'Resumo'],
    [13, 9, 8, 16, 16, 21, 10, 14, 16, 60])
li = 2
for n in SIS:
    for x in R[n]['pip_audit']:
        for jj, val in enumerate([n, x['pacote'], x['versao'], x['id'], ', '.join(x['cve']),
                                  ', '.join(x['ghsa']), SEV_PT.get(x['severidade'], x['severidade']),
                                  ', '.join(x['cwe_vulnerabilidade']),
                                  ', '.join(x['corrigido_em']), x['resumo']], 1):
            cel(wp, li, jj, val)
        li += 1

# ── Pylint ────────────────────────────────────────────────────────────
wl = wb.create_sheet('Pylint')
tipos = ['fatal', 'error', 'warning', 'refactor', 'convention']
cab(wl, 1, ['Sistema', 'Nota', 'Módulos', 'Fatal', 'Erro', 'Aviso', 'Refatoração',
            'Convenção', 'Mensagens mais frequentes'], [13, 7, 8, 7, 7, 7, 11, 10, 70])
for i, n in enumerate(SIS, 2):
    p = R[n]['pylint']
    cel(wl, i, 1, n)
    cel(wl, i, 2, p['nota'], '0.00')
    cel(wl, i, 3, p['modulos'])
    for jj, t in enumerate(tipos, 4):
        cel(wl, i, jj, p['mensagens'][t])
    top = sorted(p['por_id'].items(), key=lambda x: -x[1])[:6]
    cel(wl, i, 9, ', '.join(f'{k} ({c})' for k, c in top))

# ── Método ────────────────────────────────────────────────────────────
wm = wb.create_sheet('Método')
wm.column_dimensions['A'].width = 26
wm.column_dimensions['B'].width = 100
amb = {l.split('==')[0].lower().replace('_', '-'): l.split('==')[1] for l in
       open(os.path.join(BASE, 'ambiente_ferramentas.txt')).read().split() if '==' in l}
linhas = [
    ('Ambiente de análise', 'Ambiente virtual separado, Python 3.11, script único analisar.py.'),
    ('Bandit', f"{amb['bandit']} — bandit -r . -x '*/migrations/*,*/venv/*' -f json"),
    ('pip-audit', f"{amb['pip-audit']} — pip-audit -r <freeze> --no-deps --disable-pip -f json "
                  "(base do PyPI); severidade e CWE da falha obtidas no GitHub Advisory Database."),
    ('Radon', f"{amb['radon']} — radon raw/cc/mi -j -e '*/migrations/*,*/venv/*'"),
    ('Pylint', f"{amb['pylint']} + pylint-django {amb['pylint-django']} (astroid "
               f"{amb['astroid']}), regras padrão, arquivo pylintrc único, "
               "--django-settings-module do próprio sistema."),
    ('Django no ambiente', f"{amb['django']} (necessário para o pylint-django)."),
    ('SLOC', 'Soma do campo sloc do radon raw por arquivo .py.'),
    ('Complexidade', 'Média e máximo entre funções e métodos (incluindo funções aninhadas).'),
    ('Manutenibilidade', 'MI de cada arquivo ponderado pelo SLOC do arquivo.'),
    ('Contagem', 'Por tipo de alerta, não por instância; normalizada por KLOC (SLOC/1000).'),
    ('Mapeamento OWASP', 'CWE-259 → A07:2025; CWE-78 → A05:2025; dependências vulneráveis '
                         '(CWE-1395) → A03:2025. Conferido em cwe.mitre.org (CWE-1438, 1440, 1442).'),
]
for i, (a, b) in enumerate(linhas, 1):
    wm.cell(i, 1, a).font = Font(name=F, bold=True, size=10)
    c = wm.cell(i, 2, b)
    c.font = Font(name=F, size=10)
    c.alignment = Alignment(wrap_text=True, vertical='top')

wb.save(os.path.join(OUT, 'analise_estatica_tcc.xlsx'))

# ── LaTeX ─────────────────────────────────────────────────────────────
def valor(n, k):
    v = R[n]
    m = {'sloc': v['radon']['sloc'], 'funcoes': v['radon']['funcoes'],
         'cc_media': v['radon']['cc_media'], 'cc_max': v['radon']['cc_max'],
         'mi': v['radon']['mi'], 'pylint': v['pylint']['nota'],
         'n_bandit': v['n_bandit'], 'n_pip': v['n_pip_audit'],
         'bandit_kloc': v['bandit_kloc'], 'pip_kloc': v['pip_audit_kloc'],
         'total': v['n_estatico'], 'total_kloc': v['estatico_kloc']}
    return m[k]


def fmt(x, f):
    casas = {'0': 0, '0.0': 1, '0.00': 2}[f]
    return f'{x:.{casas}f}'.replace('.', ',')


tex = ['% Tabelas geradas por gerar_tabelas.py a partir de resultados.json.',
       '% Requer \\usepackage{float} (já presente no TCC).', '']
for k, titulo, _, f in VARS_TAB:
    tex += ['\\begin{table}[H]', '\\centering',
            f'\\caption{{{titulo} por ferramenta e por tipo de prompt.}}',
            f'\\label{{tab:{k}}}', '\\small',
            '\\begin{tabular}{lccc|ccc}', '\\hline',
            '\\textbf{Ferramenta} & \\textbf{P1} & \\textbf{P2} & \\textbf{P3} & '
            '\\textbf{Mediana} & \\textbf{Mín.} & \\textbf{Máx.} \\\\', '\\hline']
    for fe in FERR:
        vs = [valor(f'{fe}_{p}', k) for p in PROMPTS]
        tex.append(f"{NOME[fe]} & " + ' & '.join(fmt(x, f) for x in vs) + ' & ' +
                   ' & '.join(fmt(g(vs), f) for g in (median, min, max)) + ' \\\\')
    tex.append('\\hline')
    for rot, g in (('Mediana', median), ('Mínimo', min), ('Máximo', max)):
        cols = [g([valor(f'{fe}_{p}', k) for fe in FERR]) for p in PROMPTS]
        tex.append(f'\\textit{{{rot}}} & ' + ' & '.join(fmt(x, f) for x in cols) +
                   ' & & & \\\\')
    tex += ['\\hline', '\\end{tabular}', '',
            '{\\small Fonte: elaborado pela autora.}', '\\end{table}', '']

# OWASP
tex += ['\\begin{table}[H]', '\\centering',
        '\\caption{Achados da análise estática por categoria do OWASP Top 10:2025.}',
        '\\label{tab:owasp_estatico}', '\\small',
        '\\begin{tabular}{l' + 'c' * 11 + '}', '\\hline',
        '\\textbf{Sistema} & ' + ' & '.join(f'\\textbf{{{c}}}' for c in CATS) +
        ' & \\textbf{Total} \\\\', '\\hline']
for n in SIS:
    cont = {c: 0 for c in CATS}
    for t in R[n]['bandit_tipos']:
        cont[t['owasp']] += 1
    cont['A03'] += R[n]['n_pip_audit']
    fe, p = n.split('_')
    tex.append(f'{NOME[fe]} {p} & ' + ' & '.join(str(cont[c]) if cont[c] else '--'
                                                for c in CATS) +
               f' & {sum(cont.values())} \\\\')
tex += ['\\hline', '\\end{tabular}', '',
        '{\\small Fonte: elaborado pela autora.}', '\\end{table}', '']
open(os.path.join(OUT, 'tabelas_analise_estatica.tex'), 'w', encoding='utf-8').write('\n'.join(tex))
print('ok')
