"""Extrai questões das provas Igeduc (PDF em duas colunas) e casa com o gabarito.
Uso: python3 -I parse_provas.py <pasta_pdfs> <saida.json>
"""
import sys, os, re, json
import pdfplumber

PDFDIR, OUT = sys.argv[1], sys.argv[2]

SECOES = [
    "LÍNGUA PORTUGUESA", "PORTUGUÊS", "INFORMÁTICA", "NOÇÕES DE INFORMÁTICA", "RACIOCÍNIO LÓGICO",
    "MATEMÁTICA", "CONHECIMENTOS PROFISSIONAIS", "CONHECIMENTOS ESPECÍFICOS", "CONHECIMENTOS GERAIS",
    "LEGISLAÇÃO", "DIREITO", "DIREITOS HUMANOS", "ÉTICA", "ATUALIDADES", "CONHECIMENTOS REGIONAIS",
    "HISTÓRIA", "GEOGRAFIA", "TECNOLOGIA",
]
RUIDO = re.compile(r"^(pcimarkpci.*|www\.pciconcursos\.com\.br|GUARDA (CIVIL )?MUNICIPAL.*- ?\d+|\d{1,3}|Página \d+.*)$")


def colunas(page):
    w, h = page.width, page.height
    mid = w / 2
    out = []
    for bbox in ((0, 0, mid, h), (mid, 0, w, h)):
        c = page.crop(bbox)
        t = c.extract_text(x_tolerance=1.5, y_tolerance=3) or ""
        toks = t.split()
        if toks and sum(1 for k in toks if len(k) == 1) / len(toks) > 0.3:
            t = c.extract_text(x_tolerance=3.2, y_tolerance=3) or ""
        out.append(t)
    return out


import subprocess


def colunas_poppler(path, i, w, h):
    out = []
    mid = int(w / 2)
    for x, W in ((0, mid), (mid, int(w) - mid + 1)):
        r = subprocess.run(["pdftotext", "-f", str(i + 1), "-l", str(i + 1), "-x", str(x), "-y", "0",
                            "-W", str(W), "-H", str(int(h) + 1), "-r", "72", path, "-"],
                           capture_output=True, text=True)
        out.append(r.stdout)
    return out


def texto_pdf(path):
    linhas = []
    with pdfplumber.open(path) as pdf:
        for i, page in enumerate(pdf.pages):
            for col in colunas_poppler(path, i, page.width, page.height):
                for ln in col.splitlines():
                    s = ln.strip()
                    if not s or RUIDO.match(s):
                        continue
                    linhas.append(s)
    return linhas


def eh_secao(s):
    if len(s) > 70 or not s.isupper():
        return None
    base = re.sub(r"\s*\(.*?\)\s*$", "", s).strip()
    for k in SECOES:
        if base.startswith(k):
            return base
    return None


QRE = re.compile(r"^Quest[ãa]o\s+(\d{1,3})\b\s*(.*)$")
ARE = re.compile(r"^\(([A-E])\)\s*(.*)$")


def parse(linhas):
    questoes, secao, passagem, buf_livre = [], None, "", []
    cur = None

    def fecha():
        nonlocal cur
        if cur:
            questoes.append(cur)
        cur = None

    for s in linhas:
        sec = eh_secao(s)
        if sec:
            fecha()
            secao, passagem, buf_livre = sec, "", []
            continue
        m = QRE.match(s)
        if m:
            # texto livre acumulado depois da última alternativa vira passagem se for longo
            if cur and buf_livre:
                livre = " ".join(buf_livre)
                if len(livre) > 280 or re.search(r"servir[áa] de base|Leia o texto|texto a seguir", livre, re.I):
                    passagem = livre
                else:
                    if cur["alts"]:
                        k = sorted(cur["alts"])[-1]
                        cur["alts"][k] += " " + livre
            elif not cur and buf_livre:
                livre = " ".join(buf_livre)
                if len(livre) > 200:
                    passagem = livre
            buf_livre = []
            fecha()
            cur = {"num": int(m.group(1)), "secao": secao, "passagem": passagem, "enun": [m.group(2)] if m.group(2) else [], "alts": {}, "_ultima": None}
            continue
        if cur is None:
            buf_livre.append(s)
            continue
        a = ARE.match(s)
        if a and (a.group(1) == "A" or cur["_ultima"]):
            letra = a.group(1)
            esperado = "ABCDE"[len(cur["alts"])] if len(cur["alts"]) < 5 else None
            if letra == esperado:
                cur["alts"][letra] = a.group(2)
                cur["_ultima"] = letra
                buf_livre = []
                continue
        if cur["_ultima"]:
            # depois da (E): pode ser continuação ou texto livre (passagem/enunciado de bloco)
            if cur["_ultima"] == "E":
                buf_livre.append(s)
            else:
                cur["alts"][cur["_ultima"]] += " " + s
        else:
            cur["enun"].append(s)
    if cur and buf_livre and cur["alts"]:
        livre = " ".join(buf_livre)
        if len(livre) < 280:
            cur["alts"]["E"] += " " + livre
    fecha()
    return questoes


VRE = re.compile(r"^(\d{2,3})\.\s+(.*)$")


def parse_vf(linhas):
    itens, cur, secao = [], None, None
    for s in linhas:
        if re.match(r"^QUESTÕES DE CONHECIMENTOS", s):
            secao = s.replace("QUESTÕES DE ", "").strip()
            continue
        if re.match(r"^\(de \d+ a \d+\)$", s) or re.match(r"^Julgue os itens", s):
            continue
        m = VRE.match(s)
        if m and (cur is None or int(m.group(1)) == cur["num"] + 1 or (cur is None and int(m.group(1)) == 1)):
            if cur:
                itens.append(cur)
            cur = {"num": int(m.group(1)), "secao": secao, "enun": [m.group(2)]}
            continue
        if cur:
            cur["enun"].append(s)
    if cur:
        itens.append(cur)
    return itens


def limpa(t):
    t = re.sub(r"\s+", " ", t).strip()
    t = re.sub(r"(\w)- (\w)", r"\1\2", t)  # hifenização de quebra
    return t


GRE = re.compile(r"(\d{1,3})\s*[:.]\s*(Anulada|[A-EVF])\b")


def gabaritos(path):
    """Devolve lista de (titulo, {num: resp}) para blocos de guarda."""
    blocos = []
    with pdfplumber.open(path) as pdf:
        txt = "\n".join((p.extract_text() or "") for p in pdf.pages)
    linhas = txt.splitlines()
    titulo, atual = None, None
    for ln in linhas:
        pares = GRE.findall(ln)
        if pares and len(pares) >= 3:
            if atual is None:
                atual = {}
                blocos.append((titulo or "", atual))
            for n, r in pares:
                atual[int(n)] = r
        else:
            s = ln.strip()
            if s and not s.startswith("pcimark") and not re.match(r"^(TIPO|PROVA\w*)$", s):
                titulo, atual = s, None
    return blocos


def main():
    arquivos = sorted(os.listdir(PDFDIR))
    provas = [f for f in arquivos if f[:8] in ("07702e95","3ed2d06e","47f990d4","70b8d6dd","716bb278","7e032050","ac7c38f4")]
    out = []
    for f in provas:
        lin = texto_pdf(os.path.join(PDFDIR, f))
        qs = parse(lin)
        res = []
        if not qs and any(l.startswith("Julgue os itens") for l in lin):
            for it in parse_vf(lin):
                res.append({"num": it["num"], "secao": it["secao"], "passagem": "", "enunciado": limpa(" ".join(it["enun"])), "tipo": "certo_errado"})
        for q in qs:
            alts = q["alts"]
            enun = limpa(" ".join(q["enun"]))
            item = {"num": q["num"], "secao": q["secao"], "passagem": limpa(q["passagem"]) if q["passagem"] else "", "enunciado": enun}
            if len(alts) in (4, 5):
                item["tipo"] = "multipla_escolha"
                item["alternativas"] = [limpa(alts[k]) for k in "ABCDE"[:len(alts)]]
            elif not alts:
                item["tipo"] = "certo_errado"
            else:
                item["tipo"] = "incompleta"
                item["alternativas"] = [limpa(alts[k]) for k in sorted(alts)]
            res.append(item)
        out.append({"arquivo": f, "questoes": res})
        tipos = {}
        for r in res:
            tipos[r["tipo"]] = tipos.get(r["tipo"], 0) + 1
        print(f, len(res), tipos, file=sys.stderr)
    gabs = {}
    for f in arquivos:
        if "gabarito" in f:
            gabs[f] = gabaritos(os.path.join(PDFDIR, f))
    json.dump({"provas": out, "gabaritos": gabs}, open(OUT, "w"), ensure_ascii=False, indent=1)


main()
