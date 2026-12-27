import sys, json, re
sys.path.insert(0,'/home/claude/autorais')
from ctb import Q as CTB
from da_dc import DA, DC
from dh_dp_ti import DH, DP, TI
from lm_cr import LM, CR
L={'CTB':CTB,'DA':DA,'DC':DC,'DH':DH,'DP':DP,'TI':TI,'LM':LM,'CR':CR}
s=sys.argv[1]; ini=int(sys.argv[2]) if len(sys.argv)>2 else 1; fim=int(sys.argv[3]) if len(sys.argv)>3 else 999
if s=='PL':
    for q in json.load(open('/mnt/user-data/uploads/d3310b3d-attachment.txt'))['questoes']:
        print(f"## pl-{q['id']} [{q['base_legal']}] GAB={q['gabarito']}\n{q['enunciado']}")
        for a in q['alternativas']: print('  '+a)
        print('  C: '+q['comentario'][:260])
else:
    for i,q in enumerate(L[s],1):
        if 'g' not in q or not (ini<=i<=fim): continue
        print(f"## au-{s.lower()}-{i:03d} [{q['b']}] GAB={q['g']}\n{q['e']}")
        for l,a in zip('ABCDE',q['a']): print(f"  {l}{'*' if l==q['g'] else ')'} {a}")
        print('  C: '+q['c'][:220])
