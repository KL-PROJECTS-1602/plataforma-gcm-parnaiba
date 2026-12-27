import json,sys
t=json.load(open('/home/claude/topicos.json'))['T']
inv={(s,v):k for s in t for k,v in t[s].items()}
d=json.load(open('/home/claude/site/banco.json'))
pref=sys.argv[1]; ini=int(sys.argv[2]) if len(sys.argv)>2 else 0; fim=int(sys.argv[3]) if len(sys.argv)>3 else 999
qs=[q for q in d['questoes'] if q['id'].startswith('ig-'+pref) and ini<=int(q['id'].split('-')[-1])<=fim]
vistos=set()
for q in qs:
    if q['texto'] and q['texto'] not in vistos and '--semtexto' not in sys.argv:
        vistos.add(q['texto']); print(f"#### TEXTO {q['texto']}: {d['textos'][q['texto']]}\n")
    print(f"## {q['id'][3:]} {q['sigla']}/{inv[(q['sigla'],q['topico'])]} GAB={q['gabarito']}"+(f" tx={q['texto'][:4]}" if q['texto'] else ''))
    print(q['enunciado'])
    for l,a in zip('ABCDE',q['alternativas']): print(f"{l}) {a}")
