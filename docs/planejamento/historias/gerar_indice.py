#!/usr/bin/env python3
"""Mantém o índice das HUs e os links entre documentos.

Uso: python3 docs/planejamento/historias/gerar_indice.py

1. Lê cada HU (EPxx-*/HU-NNN-*.md, primeira linha "# HU-NNN — Título · M · NV").
2. Reescreve a tabela entre <!-- indice:inicio --> e <!-- indice:fim --> no README.md
   desta pasta e a lista de HUs no README.md de cada épico.
3. Transforma menções "HU-NNN" em links (e desfaz links de HUs removidas) nos .md de docs/planejamento (fora de títulos,
   blocos de código, linhas com HTML e links já existentes). estimativa.md fica como está.
"""
import os, re, glob

AQUI = os.path.dirname(os.path.abspath(__file__))
PLAN = os.path.dirname(AQUI)
INI, FIM = '<!-- indice:inicio -->', '<!-- indice:fim -->'
CAB = re.compile(r'^# (HU-\d{3}) — (.*?) · ([MSCW](?: \([^)]*\))?(?: [^·]*)?) · (.*)$')


def hus():
    out = {}
    for p in sorted(glob.glob(os.path.join(AQUI, 'EP*', 'HU-*.md'))):
        primeira = open(p, encoding='utf-8').readline().rstrip('\n')
        m = re.match(r'^# (HU-\d{3}) — (.*)$', primeira)
        if not m:
            continue
        partes = m.group(2).split(' · ')
        out[m.group(1)] = {'path': p, 'titulo': partes[0], 'prio': partes[1] if len(partes) > 1 else '',
                           'origem': ' · '.join(partes[2:]), 'epico': os.path.basename(os.path.dirname(p))}
    return out


def epicos():
    out = []
    for d in sorted(glob.glob(os.path.join(AQUI, 'EP*'))):
        t = open(os.path.join(d, 'README.md'), encoding='utf-8').readline().strip('# \n')
        out.append((os.path.basename(d), t))
    return out


def troca_bloco(path, corpo):
    s = open(path, encoding='utf-8').read()
    i, j = s.index(INI) + len(INI), s.index(FIM)
    novo = s[:i] + '\n' + corpo + '\n' + s[j:]
    if novo != s:
        open(path, 'w', encoding='utf-8').write(novo)


def tabela(lista, base):
    linhas = ['| HU | Título | Prioridade | Origem |', '|---|---|---|---|']
    for k, h in lista:
        rel = os.path.relpath(h['path'], base)
        linhas.append(f"| [{k}]({rel}) | {h['titulo']} | {h['prio']} | {h['origem']} |")
    return '\n'.join(linhas)


def indices(H):
    blocos = []
    for ep, titulo in epicos():
        lista = sorted((k, h) for k, h in H.items() if h['epico'] == ep)
        blocos.append(f'### [{titulo}]({ep}/README.md)\n\n' + tabela(lista, AQUI))
        troca_bloco(os.path.join(AQUI, ep, 'README.md'), tabela(lista, os.path.join(AQUI, ep)))
    total = len(H)
    troca_bloco(os.path.join(AQUI, 'README.md'), f'{total} HUs ativas.\n\n' + '\n\n'.join(blocos))


MENCAO = re.compile(r'(?<![\[\w/-])(HU-\d{3})(?![\w\]-]|\.md)')


def linka(H):
    arquivos = [p for p in glob.glob(os.path.join(PLAN, '**', '*.md'), recursive=True)
                if os.path.basename(p) != 'estimativa.md']
    for p in arquivos:
        base = os.path.dirname(p)
        proprio = None
        m = re.match(r'(HU-\d{3})-', os.path.basename(p))
        if m:
            proprio = m.group(1)
        s = open(p, encoding='utf-8').read()
        out, cod = [], False
        for linha in s.split('\n'):
            if linha.startswith('```'):
                cod = not cod
            if cod or linha.startswith('#') or '<' in linha and ('<a ' in linha or '<img' in linha or '<!--' in linha):
                out.append(linha)
                continue
            # link de HU: refaz o caminho (HU renomeada ou movida) ou volta a texto (HU removida)
            linha = re.sub(r'\[(HU-\d{3})\]\(([^)]*HU-\d{3}-[^)]*\.md)\)',
                           lambda mm: mm.group(1) if mm.group(1) not in H
                           else f"[{mm.group(1)}]({os.path.relpath(H[mm.group(1)]['path'], base)})", linha)
            partes = re.split(r'(\[[^\]]*\]\([^)]*\)|`[^`]*`)', linha)
            for n in range(0, len(partes), 2):
                partes[n] = MENCAO.sub(lambda mm: mm.group(1) if mm.group(1) == proprio or mm.group(1) not in H
                                       else f"[{mm.group(1)}]({os.path.relpath(H[mm.group(1)]['path'], base)})", partes[n])
            out.append(''.join(partes))
        novo = '\n'.join(out)
        if novo != s:
            open(p, 'w', encoding='utf-8').write(novo)


if __name__ == '__main__':
    H = hus()
    indices(H)
    linka(H)
    print(len(H), 'HUs')
