"""Gera o arquivo único da plataforma, com banco, edital e leis embutidos.

Uso:  python3 scripts/build_standalone.py plataforma/ saida.html

O arquivo gerado abre direto no navegador (duplo clique) e é o mesmo
que o GitHub Pages serve como index.html na raiz do repositório.
"""
import json
import sys
from pathlib import Path


def embutir(nome, dados):
    texto = json.dumps(dados, ensure_ascii=False, separators=(",", ":"))
    texto = texto.replace("<", "\\u003c")
    return f'<script type="application/json" id="d-{nome}">{texto}</script>\n'


def main(pasta, saida):
    pasta = Path(pasta)
    html = (pasta / "index.html").read_text(encoding="utf-8")
    blocos = "".join(
        embutir(n, json.loads((pasta / f"{n}.json").read_text(encoding="utf-8")))
        for n in ("banco", "edital", "leis")
    )
    marca = "</main>\n"
    assert html.count(marca) == 1, "marca </main> não encontrada uma única vez"
    html = html.replace(marca, marca + "\n" + blocos, 1)
    Path(saida).write_text(html, encoding="utf-8")
    print(f"{saida}: {len(html.encode('utf-8')) / 1024:.0f} KB")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
