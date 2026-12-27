import json,re,sys
d=json.load(open('/home/claude/extraido.json'))
MAPA={ # prova -> (gabarito, municipio, uf, ano)
 '07702e95':('8d58b459','Porto Calvo','AL',2026),
 '3ed2d06e':('03434891','Teotônio Vilela','AL',2026),
 '47f990d4':('1ce4f2dc','Altos','PI',2026),
 '70b8d6dd':('c4886c84','Jucurutu','RN',2026),
 '716bb278':('b65440ee','Campo Alegre','AL',2026),
 '7e032050':('619690d6','Tamandaré','PE',2026),
 'ac7c38f4':('8883e15e','Trindade','PE',2026),
}
gabs={f[:8]:bl for f,bl in d['gabaritos'].items()}
out=[]
for p in d['provas']:
    k=p['arquivo'][:8]
    if k not in MAPA: continue
    g,mun,uf,ano=MAPA[k]
    bl=[b for t,b in gabs[g] if 'GUARDA' in t.upper()]
    gab=bl[0]
    for q in p['questoes']:
        r=gab.get(str(q['num']))
        out.append(dict(q,municipio=mun,uf=uf,ano=ano,gab=r))
json.dump(out,open('/home/claude/mc5.json','w'),ensure_ascii=False,indent=1)
import collections
print(len(out), collections.Counter(q['gab'] for q in out))
