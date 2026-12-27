import json, re, random, hashlib, sys, collections
sys.path.insert(0, '/home/claude/autorais')
from ctb import Q as CTB
from da_dc import DA, DC
from dh_dp_ti import DH, DP, TI
from lm_cr import LM, CR
from leis_base import LEIS, NAO_LOCALIZADAS
import importlib, os
def extra(mod, nome):
    # arquivos opcionais com as questões novas (formato com o porquê de cada alternativa)
    if not os.path.exists(f'/home/claude/autorais/{mod}.py'):
        return []
    return list(getattr(importlib.import_module(mod), nome, []))
NOVAS = {s: extra('novas_' + s.lower(), 'Q') for s in ['LP', 'RLM', 'TI', 'CR', 'LM', 'CTB', 'DA', 'DC', 'DP', 'DH']}
COMENT = {}
FORA = []
# porquês das autorais antigas: id -> 5 textos na ordem original das alternativas (vazio na correta); ARM = armadilhas do banco inicial
PORQUE_ANT, ARM_ANT = {}, {}
if os.path.exists('/home/claude/autorais/porque_antigas.py'):
    _m = importlib.import_module('porque_antigas'); PORQUE_ANT = _m.P; ARM_ANT = getattr(_m, 'ARM', {})
# Dados que estão em imagem no PDF da prova e não saem na leitura do texto (conferidos na página do caderno)
REMENDOS = {
    'ig-portocalvo-15': [('Os dados foram organizados da seguinte forma: Na célula B8',
        'Os dados foram organizados da seguinte forma: A1: Setor; B1: Quantidade. A2: Administrativo; B2: 15. A3: Atendimento; B3: 20. '
        'A4: Administrativo; B4: 12. A5: Financeiro; B5: 18. A6: Administrativo; B6: 23. As linhas 7 e 8 estão vazias. Na célula B8')],
}
for f in sorted(os.listdir('/home/claude/autorais')):
    if f.startswith('coment_') and f.endswith('.py'):
        COMENT.update(importlib.import_module(f[:-3]).C)

top = json.load(open('/home/claude/topicos.json'))
T, DISC = top['T'], top['DISC']
T['CTB'] = {
 'prelim': 'Disposições preliminares: objetivos; trânsito em condições seguras; responsabilidade dos órgãos e entidades do Sistema Nacional de Trânsito (arts. 1º a 4º)',
 'snt': 'Sistema Nacional de Trânsito – SNT: composição, finalidade e competências; competências dos órgãos e entidades executivos de trânsito e rodoviários municipais (arts. 5º a 25, com ênfase nos arts. 21, 24 e 25)',
 'cetran': 'Conselhos Estaduais de Trânsito – CETRAN: composição e competências (art. 14)',
 'jari': 'Juntas Administrativas de Recursos de Infrações – JARI: composição e competências (arts. 16 e 17)',
 'circ': 'Normas gerais de circulação e conduta',
 'pedestres': 'Conduta e proteção dos pedestres e dos condutores de veículos não motorizados',
 'educ': 'Educação para o trânsito e cidadania',
 'sinal': 'Sinalização de trânsito: espécies, hierarquia e obediência',
 'eng': 'Engenharia de tráfego, operação, fiscalização e policiamento ostensivo de trânsito',
 'veic': 'Veículos: classificação, segurança, registro, licenciamento e identificação – noções',
 'habil': 'Habilitação: requisitos e categorias – noções',
 'infr': 'Infrações de trânsito: conceito; responsabilidade; infrações de competência municipal; autuação; agente da autoridade de trânsito (art. 280, § 4º)',
 'penal': 'Penalidades e medidas administrativas: espécies; aplicação; remoção, retenção e recolhimento de veículo e de documentos',
 'proc': 'Processo administrativo de trânsito: autuação e notificação; defesa da autuação; recursos à JARI e ao CETRAN',
 'crimes': 'Crimes de trânsito (arts. 291 a 312-B)',
}
T['LM'] = {
 'lom_org': 'Lei Orgânica do Município de Parnaíba: organização do Município',
 'lom_comp': 'Lei Orgânica do Município de Parnaíba: competências municipais',
 'lom_poderes': 'Lei Orgânica do Município de Parnaíba: Poderes municipais e sua composição',
 'lom_adm': 'Lei Orgânica do Município de Parnaíba: Administração Pública municipal; servidores públicos municipais',
 'l1989': 'Lei Municipal nº 1.989/2003: criação, organização e atribuições da Guarda Civil Municipal de Parnaíba',
 'l1989_reg': 'Lei Municipal nº 1.989/2003: regime de trabalho, jornada e escalas (arts. 28 a 31)',
 'lc': 'LC nº 023/2013 e LC nº 010/2017, com as alterações das LCs nº 014/2017, 020/2018, 053/2021 e 096/2025: estrutura administrativa; cargo de Guarda Civil Municipal; requisitos de ingresso e atribuições',
 'estatuto': 'Lei Municipal nº 1.366/1992 – Estatuto dos Servidores Públicos do Município de Parnaíba: deveres, proibições, responsabilidades e regime disciplinar',
}
T['CR'] = {
 'hist': 'Aspectos históricos do Município de Parnaíba: origem, povoamento, formação e evolução político-administrativa',
 'geo': 'Aspectos geográficos: localização, limites, relevo, clima, hidrografia (Rio Parnaíba e Delta do Parnaíba), vegetação, população e organização territorial',
 'cult': 'Aspectos culturais: manifestações culturais, festas populares, personalidades, patrimônio histórico, artístico e arquitetônico do Município',
 'polit': 'Organização política e administrativa do Município e símbolos municipais',
 'econ': 'Aspectos econômicos: principais atividades econômicas, comércio, serviços, turismo, agropecuária e extrativismo',
}

LET = 'ABCDE'
banco, textos = [], {}


def texto_id(t):
    if not t:
        return ''
    h = hashlib.md5(t.encode()).hexdigest()[:8]
    textos[h] = t
    return h


RUID = re.compile(r'\s*(GUARDA (CIVIL )?MUNICIPAL( - \d+)?|CONCURSO PÚBLICO.*|TEOT[ÔO]NIO VILELA.*|PREFEITURA MUNICIPAL DE [A-ZÇÃÕÉÍÓÚ ]+)\s*$')


def limpa(s):
    return RUID.sub('', s).strip()


# 1) Provas Igeduc
for q in json.load(open('/home/claude/banco_provas.json')):
    q = dict(q)
    q['enunciado'] = limpa(q['enunciado'])
    q['alternativas'] = [limpa(a) for a in q['alternativas']]
    for de, para in REMENDOS.get(q['id'], []):
        assert de in q['enunciado'], ('remendo não se aplica', q['id'])
        q['enunciado'] = q['enunciado'].replace(de, para)
    tb = q.pop('texto_base')
    fx = re.search(r'quest[õo]es\s+(?:de\s+)?(\d+)\s+a\s+(\d+)', tb[:200]) if tb else None
    if fx and not (int(fx.group(1)) <= int(q['id'].split('-')[-1]) <= int(fx.group(2))):
        tb = ''   # a questão está fora da faixa a que o texto-base serve
    q['texto'] = texto_id(tb)
    q['armadilha'] = ''
    cm = COMENT.get(q['id'])
    if cm and cm.get('fora'):
        FORA.append((q['id'], cm['c'])); continue      # matéria fora do Anexo II
    if cm:
        q['comentario'] = cm['c']; q['armadilha'] = cm.get('t', ''); q['base_legal'] = cm.get('b', q.get('base_legal', ''))
        if cm.get('p'):
            assert len(cm['p']) == len(q['alternativas']), q['id']
            gi_ = LET.index(q['gabarito'])
            q['porque'] = [w or (cm['c'] if j == gi_ else '') for j, w in enumerate(cm['p'])]
            assert all(q['porque']), ('porquê vazio', q['id'])
        if cm.get('nm'): q['norma'] = cm['nm']
        if cm.get('d'): q['dica'] = cm['d']
        if cm.get('k'):      # reclassificação conferida na leitura da questão
            s_, k_ = cm['k']; q['sigla'] = s_; q['disciplina'] = DISC[s_]; q['topico'] = T[s_][k_]
        q['comentario_ia'] = True
    banco.append(q)

# 2) Banco inicial do usuário (16 questões autorais, revisada=false)
anexo = json.load(open('/mnt/user-data/uploads/d3310b3d-attachment.txt'))
MAPA_ANEXO = {'dp-0001': ('DP', 'ilicitude'), 'dp-0002': ('DP', 'adm'), 'dp-0003': ('DP', 'mariapenha'), 'dp-0004': ('DP', 'drogas'),
              'dp-0005': ('DP', 'liberdade'), 'cc-0001': ('DC', 'seg'), 'cc-0002': ('DC', 'art5'), 'cc-0003': ('DC', 'art5'),
              'dh-0001': ('DH', 'flagrante'), 'dh-0002': ('DH', 'preso'), 'dh-0003': ('DH', 'cadh'), 'da-0001': ('DA', 'resp'),
              'da-0002': ('DA', 'policia'), 'da-0003': ('DA', 'bens'), 'ct-0001': ('CTB', 'prelim'), 'ct-0002': ('CTB', 'crimes')}
# Atualização conferida: a Lei nº 14.994/2024 mudou a pena do art. 24-A da Lei Maria da Penha (antes, detenção de 3 meses a 2 anos)
REMENDO_PL = {'dp-0003': dict(
    alternativas=['A) A pena é de reclusão, de 2 a 5 anos, e multa.', 'B) A pena é de reclusão, de 1 a 4 anos.', 'C) A única sanção prevista é a multa.',
                  'D) A pena é de detenção, de 3 meses a 2 anos.', 'E) A conduta é punida apenas com advertência.'],
    comentario='Desde a Lei nº 14.994/2024, o art. 24-A prevê reclusão de dois a cinco anos e multa para quem descumpre decisão judicial que defere medida protetiva de urgência. A redação anterior previa detenção de três meses a dois anos.')}
for q in anexo['questoes']:
    if q['id'] in REMENDO_PL: q = dict(q, **REMENDO_PL[q['id']])
    s, k = MAPA_ANEXO[q['id']]
    alts = [re.sub(r'^[A-E]\)\s*', '', a) for a in q['alternativas']]
    banco.append({'id': 'pl-' + q['id'], 'disciplina': DISC[s], 'sigla': s, 'topico': T[s][k], 'tipo': 'multipla_escolha',
                  'dificuldade': {'facil': 'facil', 'medio': 'medio', 'dificil': 'dificil'}[q['dificuldade']], 'texto': '',
                  'enunciado': q['enunciado'], 'alternativas': alts, 'gabarito': q['gabarito'], 'base_legal': q['base_legal'],
                  'comentario': q['comentario'], 'armadilha': ARM_ANT.get('pl-' + q['id'], ''), 'origem': 'Autoral (banco inicial do projeto)',
                  'fonte_tipo': 'autoral', 'revisada': False, 'banca_estilo': 'Igeduc'})
    pq_ = PORQUE_ANT.get('pl-' + q['id'])
    if pq_:
        assert len(pq_) == 5, q['id']; gi_ = LET.index(q['gabarito'])
        banco[-1]['porque'] = [w or (q['comentario'] if j == gi_ else '') for j, w in enumerate(pq_)]
        assert all(banco[-1]['porque']), ('porquê vazio', q['id'])

# 3) Autorais desta montagem
DIF = {'f': 'facil', 'm': 'medio', 'd': 'dificil'}
ANTIGAS = {'CTB': CTB, 'DA': DA, 'DC': DC, 'DH': DH, 'DP': DP, 'TI': TI, 'LM': LM, 'CR': CR}
for sigla in ['LP', 'RLM', 'TI', 'CR', 'LM', 'CTB', 'DA', 'DC', 'DP', 'DH']:
    lst = list(ANTIGAS.get(sigla, [])) + NOVAS[sigla]
    for i, q in enumerate(lst, 1):
        qid = f"au-{sigla.lower()}-{i:03d}"
        if 'g' in q:      # formato antigo: a = 5 textos, g = letra da correta
            pares = [(a, '') for a in q['a']]
            ci = LET.index(q['g'])
            pq_ant = PORQUE_ANT.get(qid)      # porquês na ordem original de q['a']
            if pq_ant:
                assert len(pq_ant) == 5, qid
                pares = [(a, w) for (a, _), w in zip(pares, pq_ant)]
        else:             # formato novo: a[0] é a correta; as demais são (texto, por que está errada)
            assert isinstance(q['a'][0], str) and all(isinstance(x, tuple) and len(x) == 2 for x in q['a'][1:]), qid
            pares = [(q['a'][0], q.get('pc', q['c']))] + list(q['a'][1:])
            ci = 0
        assert len(pares) == 5, qid
        assert len({a for a, _ in pares}) == 5, ('alternativa repetida', qid)
        ordem = list(range(5))
        if not any(re.match(r'^[A-E]\.$', a) for a, _ in pares):
            random.Random(qid).shuffle(ordem)
        alts = [pares[j][0] for j in ordem]
        gab = LET[ordem.index(ci)]
        item = {'id': qid, 'disciplina': DISC[sigla], 'sigla': sigla, 'topico': T[sigla][q['k']], 'tipo': 'multipla_escolha',
                'dificuldade': DIF[q['n']], 'texto': '', 'enunciado': q['e'], 'alternativas': alts, 'gabarito': gab,
                'base_legal': q['b'], 'comentario': q['c'], 'armadilha': q['t'], 'origem': 'Autoral (montagem da plataforma, dez/2026)',
                'fonte_tipo': 'autoral', 'revisada': False, 'banca_estilo': 'Igeduc'}
        if any(w for _, w in pares):
            item['porque'] = [pares[j][1] or (q['c'] if j == ci else '') for j in ordem]
        if q.get('nm'): item['norma'] = q['nm']
        if q.get('d'): item['dica'] = q['d']
        banco.append(item)

# dificuldade das provas: estimativa simples pelo tamanho (para o Jogo do Milhão)
for q in banco:
    if q['fonte_tipo'] == 'prova_anterior':
        n = len(q['enunciado']) + sum(len(a) for a in q['alternativas'])
        q['dificuldade'] = 'facil' if n < 900 else ('medio' if n < 1700 else 'dificil')

ids = [q['id'] for q in banco]
assert len(ids) == len(set(ids)), [k for k, v in collections.Counter(ids).items() if v > 1]
for q in banco:
    assert q['gabarito'] in LET[:len(q['alternativas'])], q['id']

edital = {
 'concurso': 'Guarda Civil Municipal de Parnaíba (PI) – Edital nº 001/2026', 'banca': 'Instituto Igeduc',
 'publicacao_edital': '2026-11-30', 'data_prova': '2027-04-11', 'duracao_min': 240, 'nota_minima': 60,
 'disciplinas': [
   {'sigla': 'LP', 'nome': DISC['LP'], 'grupo': 'Conhecimentos Gerais', 'n': 10, 'peso': 1.5},
   {'sigla': 'RLM', 'nome': DISC['RLM'], 'grupo': 'Conhecimentos Gerais', 'n': 5, 'peso': 1},
   {'sigla': 'TI', 'nome': DISC['TI'], 'grupo': 'Conhecimentos Gerais', 'n': 5, 'peso': 1},
   {'sigla': 'CR', 'nome': DISC['CR'], 'grupo': 'Conhecimentos Gerais', 'n': 5, 'peso': 1},
   {'sigla': 'LM', 'nome': DISC['LM'], 'grupo': 'Conhecimentos Gerais', 'n': 5, 'peso': 1},
   {'sigla': 'CTB', 'nome': DISC['CTB'], 'grupo': 'Conhecimentos Específicos', 'n': 10, 'peso': 2.5},
   {'sigla': 'DA', 'nome': DISC['DA'], 'grupo': 'Conhecimentos Específicos', 'n': 5, 'peso': 1.5},
   {'sigla': 'DC', 'nome': DISC['DC'], 'grupo': 'Conhecimentos Específicos', 'n': 5, 'peso': 2.5},
   {'sigla': 'DP', 'nome': DISC['DP'], 'grupo': 'Conhecimentos Específicos', 'n': 5, 'peso': 2.5},
   {'sigla': 'DH', 'nome': DISC['DH'], 'grupo': 'Conhecimentos Específicos', 'n': 5, 'peso': 1.5},
 ],
 'topicos': {s: list(T[s].values()) for s in ['LP', 'RLM', 'TI', 'CR', 'LM', 'CTB', 'DA', 'DC', 'DP', 'DH']},
 'desempate': ['Idoso (60 anos ou mais)', 'Maior pontuação em Legislação de Trânsito', 'Maior idade', 'Ter exercido a função de jurado', 'Sorteio público'],
}

json.dump({'questoes': banco, 'textos': textos}, open('/home/claude/site/banco.json', 'w'), ensure_ascii=False, separators=(',', ':'))
json.dump(edital, open('/home/claude/site/edital.json', 'w'), ensure_ascii=False, indent=1)
json.dump({'leis': LEIS, 'nao_localizadas': NAO_LOCALIZADAS}, open('/home/claude/site/leis.json', 'w'), ensure_ascii=False, indent=1)

c = collections.Counter((q['sigla'], q['fonte_tipo']) for q in banco)
print(len(banco), 'questões;', len(textos), 'textos-base')
for s in ['LP', 'RLM', 'TI', 'CR', 'LM', 'CTB', 'DA', 'DC', 'DP', 'DH']:
    print(s, 'provas', c[(s, 'prova_anterior')], 'autorais', c[(s, 'autoral')])
print('gabaritos', collections.Counter(q['gabarito'] for q in banco))
cov = collections.Counter((q['sigla'], q['topico']) for q in banco)
falta = [(s, t[:60]) for s in T for t in T[s].values() if cov[(s, t)] == 0]
print('tópicos sem questão:', len(falta))
for f in falta:
    print('  ', f)
print('fora do Anexo II (retiradas):', len(FORA), [i for i, _ in FORA])
