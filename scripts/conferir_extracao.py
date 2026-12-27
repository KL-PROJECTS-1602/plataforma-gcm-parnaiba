"""Confere cada questão extraída contra uma segunda leitura do PDF (pdftotext -layout por coluna).
Marca as que não batem, para revisão manual."""
import json, re, subprocess, sys, unicodedata
import pdfplumber
PROVAS = {'portocalvo': '07702e95', 'teotoniovi': '3ed2d06e', 'altos': '47f990d4', 'jucurutu': '70b8d6dd',
          'campoalegr': '716bb278', 'tamandare': '7e032050', 'trindade': 'ac7c38f4'}
import os
arqs = {f[:8]: f for f in os.listdir('pdfs')}
def norm(s):
    s = unicodedata.normalize('NFKC', s)
    s = re.sub(r'(\w)-\s+(\w)', r'\1\2', s)
    return re.sub(r'[\s\-­]+', '', s).lower()
segunda = {}
for k, h in PROVAS.items():
    path = 'pdfs/' + arqs[h]
    partes = []
    with pdfplumber.open(path) as pdf:
        for i, page in enumerate(pdf.pages):
            w, hh = page.width, page.height; mid = int(w / 2)
            for x, W in ((0, mid), (mid, int(w) - mid + 1)):
                r = subprocess.run(['pdftotext', '-layout', '-f', str(i + 1), '-l', str(i + 1), '-x', str(x), '-y', '0', '-W', str(W), '-H', str(int(hh) + 1), '-r', '72', path, '-'], capture_output=True, text=True)
                RU = re.compile(r"^(pcimarkpci.*|www\.pciconcursos\.com\.br|GUARDA (CIVIL )?MUNICIPAL.*- ?\d+|\d{1,3}|Página \d+.*|CONCURSO PÚBLICO.*|PREFEITURA .*|TEOT[ÔO]NIO VILELA.*)$")
                partes.append('\n'.join(l for l in r.stdout.splitlines() if l.strip() and not RU.match(l.strip())))
    segunda[k] = norm(' '.join(partes))
qs = json.load(open('site/banco.json'))['questoes']
ruins = []
for q in qs:
    if q['fonte_tipo'] != 'prova_anterior': continue
    k = q['id'].split('-')[1]
    base = segunda[k]
    falhas = []
    e = norm(q['enunciado'])
    # compara em pedaços de 60 caracteres normalizados
    ped = [e[i:i + 60] for i in range(0, len(e), 60)]
    miss = sum(1 for p in ped if len(p) > 15 and p not in base)
    if miss: falhas.append(f'enunciado {miss}/{len(ped)}')
    for i, a in enumerate(q['alternativas']):
        n = norm(a)
        ped = [n[j:j + 50] for j in range(0, len(n), 50)]
        if any(len(p) > 8 and p not in base for p in ped): falhas.append('alt ' + 'ABCDE'[i])
    if falhas:
        # mostra o trecho original aproximado do primeiro pedaço que não bateu
        e0 = q['enunciado']; alvo = None
        ped = [e[i:i + 60] for i in range(0, len(e), 60)]
        for idx, p_ in enumerate(ped):
            if len(p_) > 15 and p_ not in base:
                # posição aproximada no original
                cnt = 0; ini = 0
                for pos, ch in enumerate(e0):
                    if not re.match(r'[\s\-­]', ch): cnt += 1
                    if cnt >= idx * 60: ini = pos; break
                alvo = e0[max(0, ini - 20):ini + 130]; break
        ruins.append((q['id'], falhas, alvo))
print(len(ruins), 'de', sum(1 for q in qs if q['fonte_tipo'] == 'prova_anterior'))
import collections
print(collections.Counter(r[0].split('-')[1] for r in ruins))
for r in ruins: print(r)
json.dump(ruins, open('conferir.json', 'w'))
