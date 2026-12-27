"""Classifica as questões extraídas nas disciplinas e tópicos do Anexo II do edital de Parnaíba.
Descarta o que é de outro município ou fora do conteúdo programático.
"""
import json, re, collections

qs = json.load(open('/home/claude/mc5.json'))

# Tópicos (trechos literais do Anexo II)
T = {
 'LP': {
  'interp': 'Compreensão e interpretação de textos de gêneros variados',
  'generos': 'Reconhecimento de tipos e gêneros textuais',
  'orto': 'Domínio da ortografia oficial. Emprego das letras',
  'acento': 'Acentuação gráfica',
  'hifen': 'Emprego do hífen',
  'coesao': 'Domínio dos mecanismos de coesão textual. Emprego de elementos de referenciação, substituição e repetição, de conectores e de outros elementos de sequenciação textual',
  'verbos': 'Emprego de tempos e modos verbais',
  'classes': 'Domínio da estrutura morfossintática do período. Emprego das classes de palavras',
  'coord': 'Relações de coordenação entre orações e entre termos da oração',
  'subord': 'Relações de subordinação entre orações e entre termos da oração',
  'pont': 'Emprego dos sinais de pontuação',
  'conc': 'Concordância verbal e nominal',
  'reg': 'Regência verbal e nominal',
  'crase': 'Emprego do sinal indicativo de crase',
  'pron': 'Colocação dos pronomes átonos',
  'reesc': 'Reescrita de frases e parágrafos do texto',
  'signif': 'Significação das palavras',
 },
 'RLM': {
  'logica': 'Estruturas lógicas. Proposições simples e compostas. Conectivos lógicos. Tabelas-verdade',
  'equiv': 'Equivalências lógicas e negação de proposições',
  'argum': 'Lógica de argumentação. Validade de argumentos. Diagramas lógicos',
  'seq': 'Sequências lógicas envolvendo números, letras e figuras',
  'reais': 'Números reais: operações; expressões numéricas; múltiplos e divisores; MDC e MMC; problemas',
  'equa': 'Equações e inequações de 1º e de 2º graus: resolução e problemas',
  'prop': 'Proporcionalidade: razões e proporções; divisão proporcional; média aritmética; regras de três; porcentagem',
  'comb': 'Noções de análise combinatória e de probabilidade',
  'sit': 'Resolução de situações-problema',
 },
 'TI': {
  'hard': 'Conceitos básicos de hardware e software; sistema operacional; uso de periféricos',
  'office': 'Edição de textos, planilhas e apresentações',
  'arq': 'Conceitos de organização e de gerenciamento de arquivos, pastas e programas',
  'redes': 'Redes de computadores: conceitos básicos; LAN, MAN e WAN; meios de transmissão; equipamentos de rede',
  'internet': 'Internet e intranet: navegação na web; busca e pesquisa; correio eletrônico',
  'nuvem': 'Armazenamento em nuvem: serviços, sincronização, compartilhamento e backup',
  'seg': 'Noções de segurança da informação; códigos maliciosos; engenharia social; golpes eletrônicos',
  'ia': 'Noções de inteligência artificial',
  'video': 'Noções de sistemas de videomonitoramento urbano e de registro eletrônico de ocorrências',
 },
 'DP': {
  'geral': 'Parte Geral: aplicação da lei penal; crime – conduta, resultado, nexo causal e tipicidade; crime consumado e tentado; desistência voluntária, arrependimento eficaz e arrependimento posterior; crime impossível',
  'ilicitude': 'Causas de exclusão da ilicitude – estado de necessidade, legítima defesa, estrito cumprimento de dever legal e exercício regular de direito; excesso',
  'culpab': 'Culpabilidade e imputabilidade penal – inimputabilidade, menoridade, emoção, paixão e embriaguez',
  'concurso': 'Concurso de pessoas; concurso de crimes',
  'vida': 'Crimes contra a vida; lesões corporais; periclitação da vida e da saúde e rixa',
  'liberdade': 'Crimes contra a liberdade individual – constrangimento ilegal, ameaça, sequestro e cárcere privado, violação de domicílio, perseguição (art. 147-A) e violência psicológica contra a mulher (art. 147-B)',
  'patrimonio': 'Crimes contra o patrimônio – furto, roubo, extorsão, dano, apropriação indébita, estelionato e receptação',
  'sexual': 'Crimes contra a dignidade sexual – estupro, importunação sexual, assédio sexual e registro não autorizado da intimidade sexual',
  'fe': 'Crimes contra a fé pública – falsa identidade, falsificação e uso de documento falso',
  'paz': 'Crimes contra a paz pública',
  'adm': 'Crimes contra a Administração Pública – praticados por funcionário público e por particular',
  'racismo': 'Lei nº 7.716/1989 – crimes resultantes de preconceito de raça ou cor',
  'hediondos': 'Lei nº 8.072/1990 – crimes hediondos',
  'tortura': 'Lei nº 9.455/1997 – crimes de tortura',
  'armas': 'Lei nº 10.826/2003 – SINARM, registro, posse e porte de arma de fogo, porte pelas guardas municipais e crimes',
  'mariapenha': 'Lei nº 11.340/2006 – violência doméstica e familiar, medidas protetivas, art. 12-C e art. 24-A',
  'drogas': 'Lei nº 11.343/2006 – art. 28, crimes dos arts. 33 a 39, art. 40 e distinção entre usuário e traficante',
  'eca': 'Lei nº 8.069/1990 – ECA: ato infracional, medidas socioeducativas e crimes',
  'idoso': 'Lei nº 10.741/2003 – Estatuto da Pessoa Idosa: crimes',
  'pcd': 'Lei nº 13.146/2015 – Estatuto da Pessoa com Deficiência: crimes e infrações',
  'abuso': 'Lei nº 13.869/2019 – Lei de Abuso de Autoridade',
 },
 'DA': {
  'conceito': 'Administração Pública: conceito; administração direta e indireta; órgãos públicos; agentes públicos',
  'principios': 'Princípios da Administração Pública',
  'poderes': 'Poderes administrativos: hierárquico, disciplinar, regulamentar e de polícia',
  'policia': 'Poder de polícia: conceito; atributos; ciclo de polícia; limites; abuso e desvio de finalidade',
  'ato': 'Ato administrativo: conceito; elementos; atributos; atos vinculados e discricionários; anulação e revogação',
  'servicos': 'Serviços públicos',
  'bens': 'Bens públicos',
  'resp': 'Responsabilidade civil do Estado: art. 37, § 6º, da Constituição Federal',
  'gm': 'Estatuto Geral das Guardas Municipais (Lei nº 13.022/2014)',
 },
 'DC': {
  'fund': 'Princípios fundamentais da República (arts. 1º a 4º)',
  'art5': 'Direitos e deveres individuais e coletivos (art. 5º)',
  'sociais': 'Direitos sociais (art. 6º); nacionalidade (arts. 12 e 13); direitos políticos (arts. 14 a 16)',
  'remedios': 'Remédios constitucionais: habeas corpus, habeas data, mandado de segurança, mandado de injunção e ação popular',
  'org': 'Organização do Estado: organização político-administrativa (arts. 18 e 19); competências (arts. 21 a 24 e 30); o Município (arts. 29 a 31)',
  'admcf': 'Administração Pública na Constituição (arts. 37 a 41)',
  'seg': 'Segurança pública (art. 144), com ênfase nos §§ 8º e 10',
 },
 'DH': {
  'conceito': 'Conceito e características dos direitos humanos; universalidade, indivisibilidade e interdependência',
  'dudh': 'Declaração Universal dos Direitos Humanos de 1948',
  'cadh': 'Convenção Americana sobre Direitos Humanos (Decreto nº 678/1992); Comissão e Corte Interamericanas',
  'cf': 'Direitos humanos na Constituição de 1988; incorporação de tratados (art. 5º, §§ 2º e 3º)',
  'flagrante': 'Prisão em flagrante (CPP, arts. 301 a 310); flagrante preparado e esperado (Súmula 145 do STF)',
  'busca': 'Busca pessoal e busca domiciliar (CPP, arts. 240 a 250)',
  'custodia': 'Presunção de inocência; audiência de custódia; relaxamento da prisão ilegal; liberdade provisória e habeas corpus',
  'preso': 'Direitos da pessoa presa; tratamento das pessoas privadas de liberdade; Regras de Mandela; Súmula Vinculante nº 11',
  'tco': 'Termo circunstanciado e infrações de menor potencial ofensivo (Lei nº 9.099/1995, arts. 69 a 76)',
  'adolescente': 'Apreensão de adolescente e garantias processuais (Lei nº 8.069/1990, arts. 171 a 178)',
 },
}
DISC = {'LP': 'Língua Portuguesa', 'RLM': 'Raciocínio Lógico e Matemático', 'TI': 'Conhecimentos de TI e Comunicação',
        'CR': 'Conhecimentos Regionais de Parnaíba', 'LM': 'Legislação Municipal', 'CTB': 'Legislação de Trânsito',
        'DA': 'Direito Administrativo', 'DC': 'Direito Constitucional', 'DP': 'Direito Penal', 'DH': 'Direitos Humanos'}


def has(t, *ks):
    return any(re.search(k, t, re.I) for k in ks)


def lp(t, e):
    for k, pats in [('crase', ['crase', 'acento grave']), ('conc', ['concordância']), ('reg', ['regência']),
                    ('pont', ['pontuação', 'vírgula', 'ponto e vírgula', 'dois-pontos', 'travessão']),
                    ('acento', ['acentua', 'acento gráfico']), ('hifen', ['hífen']), ('pron', ['colocação pronominal', 'próclise', 'ênclise', 'mesóclise']),
                    ('verbos', ['tempo verbal', 'modo verbal', 'subjuntivo', 'indicativo', 'tempo e ao modo', 'forma verbal']),
                    ('signif', ['sinônim', 'antônim', 'significado', 'sentido do termo', 'sentido da palavra', 'substituição por']),
                    ('generos', ['gênero textual', 'tipo textual', 'tipologia']),
                    ('reesc', ['reescrita', 'reescrev']), ('subord', ['subordinad']), ('coord', ['coordenad']),
                    ('coesao', ['coesão', 'retoma', 'referente', 'pronome relativo', 'conectivo', 'conector', 'anafór', 'elementos pronominais']),
                    ('classes', ['classe de palavra', 'classifica-se como', 'morfológic', 'substantivo', 'adjetivo', 'advérbio', 'preposição']),
                    ('orto', ['ortografia', 'grafia'])]:
        if has(e, *pats):
            return k
    return 'interp'


def rlm(t):
    for k, pats in [('equiv', ['equivalent', 'negação']), ('logica', ['proposiç', 'conectivo', 'tabela-verdade', 'tabela verdade', '¬', '∧', '∨', '→']),
                    ('argum', ['argumento', 'premissa', 'conclusão', 'silogismo', 'todos os', 'nenhum']), ('seq', ['sequência']),
                    ('comb', ['probabilidade', 'combinaç', 'arranjo', 'permutaç', 'anagrama', 'maneiras distintas', 'formas distintas']),
                    ('prop', ['porcent', '%', 'razão', 'proporç', 'regra de três', 'média']),
                    ('equa', ['equação', 'inequação']), ('reais', ['mmc', 'mdc', 'múltiplo', 'divisor', 'mínimo múltiplo'])]:
        if has(t, *pats):
            return k
    return 'sit'


def ti(t):
    for k, pats in [('ia', ['inteligência artificial', 'aprendizado de máquina', 'prompt', 'generativ', 'reconhecimento facial']),
                    ('video', ['videomonitoramento', 'câmeras de monitoramento', 'registro eletrônico de ocorr']),
                    ('seg', ['phishing', 'malware', 'vírus', 'ransomware', 'senha', 'engenharia social', 'golpe', 'autenticação', 'criptograf', 'backup']),
                    ('nuvem', ['nuvem', 'onedrive', 'google drive', 'sincroniza']),
                    ('redes', ['rede local', 'lan', 'wan', 'roteador', 'switch', 'fibra', 'wi-fi', 'protocolo', 'endereço ip']),
                    ('internet', ['navegador', 'e-mail', 'correio eletrônico', 'intranet', 'url', 'site']),
                    ('office', ['word', 'excel', 'planilha', 'writer', 'calc', 'powerpoint', 'impress', 'documento', 'célula', 'ctrl']),
                    ('arq', ['pasta', 'arquivo', 'explorador']),
                    ]:
        if has(t, *pats):
            return k
    return 'hard'


def especificos(t):
    """Retorna (disc, topico) ou ('X', motivo) para descartar."""
    if has(t, r'Lei Complementar Municipal', r'Lei Org[âa]nica do Munic[íi]pio', r'Lei Municipal n', r'Estatuto dos Servidores do Munic',
           r'Teot[ôo]nio Vilela', r'Porto Calvo', r'Jucurutu', r'Campo Alegre', r'Tamandar[ée]', r'Trindade', r'\bAltos\b', r'Mosquito'):
        return 'X', 'outro município'
    if has(t, r'13\.675', r'Sistema Único de Segurança Pública', r'\bSUSP\b', r'Política Nacional de Segurança Pública e Defesa Social'):
        return 'X', 'SUSP (fora do edital)'
    if has(t, r'8\.429', r'improbidade'):
        return 'X', 'improbidade (fora do edital)'
    if has(t, r'9\.784', r'processo administrativo federal'):
        return 'X', 'processo administrativo (fora do edital)'
    if has(t, r'Sistema Nacional de Pol[íi]ticas P[úu]blicas sobre Drogas', r'SISNAD') and not has(t, r'art\. ?(28|33|34|35|36|37|38|39|40)'):
        return 'X', 'SISNAD (fora do recorte do edital)'
    if has(t, r'Congresso Nacional', r'Senado Federal', r'processo legislativo', r'medida provisória'):
        return 'X', 'Poder Legislativo federal (fora do edital)'
    if has(t, r'13\.022', r'Estatuto Geral das Guardas'):
        return 'DA', 'gm'
    if has(t, r'13\.869', r'abuso de autoridade'):
        return 'DP', 'abuso'
    if has(t, r'10\.826', r'Estatuto do Desarmamento', r'arma de fogo'):
        return 'DP', 'armas'
    if has(t, r'11\.340', r'Maria da Penha', r'medida protetiva', r'violência doméstica'):
        return 'DP', 'mariapenha'
    if has(t, r'11\.343', r'Lei de Drogas', r'droga'):
        return 'DP', 'drogas'
    if has(t, r'9\.455', r'tortura'):
        return 'DP', 'tortura'
    if has(t, r'8\.072', r'hediondo'):
        return 'DP', 'hediondos'
    if has(t, r'7\.716', r'raça ou cor', r'racismo', r'injúria racial', r'preconceito'):
        return 'DP', 'racismo'
    if has(t, r'10\.741', r'pessoa idosa', r'Estatuto do Idoso'):
        return 'DP', 'idoso'
    if has(t, r'13\.146', r'pessoa com deficiência'):
        return 'DP', 'pcd'
    if has(t, r'9\.099', r'termo circunstanciado', r'menor potencial ofensivo'):
        return 'DH', 'tco'
    if has(t, r'8\.069', r'Estatuto da Criança', r'adolescente', r'ato infracional'):
        if has(t, r'apreens', r'art\. ?17[1-8]'):
            return 'DH', 'adolescente'
        return 'DP', 'eca'
    if has(t, r'Súmula Vinculante n?º? ?11', r'algema'):
        return 'DH', 'preso'
    if has(t, r'busca pessoal', r'busca domiciliar', r'fundada suspeita'):
        return 'DH', 'busca'
    if has(t, r'flagrante') and has(t, r'Código de Processo Penal', r'CPP', r'auto de prisão', r'nota de culpa'):
        return 'DH', 'flagrante'
    if has(t, r'audiência de custódia', r'relaxamento'):
        return 'DH', 'custodia'
    if has(t, r'Convenção Americana', r'Pacto de São José', r'Corte Interamericana'):
        return 'DH', 'cadh'
    if has(t, r'Declaração Universal'):
        return 'DH', 'dudh'
    if has(t, r'Código de Trânsito', r'9\.503', r'\bCTB\b'):
        return 'CTB', 'ctb'
    if has(t, r'Constitui'):
        if has(t, r'144', r'segurança pública'):
            return 'DC', 'seg'
        if has(t, r'habeas', r'mandado de segurança', r'mandado de injunção', r'ação popular', r'instrumentos processuais'):
            return 'DC', 'remedios'
        if has(t, r'competência', r'entes federativos', r'repartição'):
            return 'DC', 'org'
        if has(t, r'servidor', r'cargo', r'estabilidade', r'concurso', r'acumula'):
            return 'DC', 'admcf'
        if has(t, r'fundamentos', r'objetivos fundamentais', r'relações internacionais'):
            return 'DC', 'fund'
        if has(t, r'nacionalidade', r'direitos políticos', r'direitos sociais'):
            return 'DC', 'sociais'
        return 'DC', 'art5'
    # Código Penal
    if has(t, r'Código Penal', r'Decreto-Lei (federal )?n?º? ?2\.848', r'Decreto-Lei'):
        for k, pats in [('adm', ['peculato', 'concussão', 'corrupção', 'prevaricação', 'desacato', 'resistência', 'desobediência', 'condescendência', 'advocacia administrativa', 'violência arbitrária', 'funcionário público', 'moralidade administrativa']),
                        ('fe', ['falsa identidade', 'documento falso', 'falsifica', 'identificação pessoal']),
                        ('paz', ['associação criminosa', 'incitação', 'apologia', 'milícia']),
                        ('sexual', ['estupro', 'importunação', 'assédio sexual', 'dignidade sexual', 'intimidade sexual']),
                        ('patrimonio', ['furto', 'roubo', 'extorsão', 'dano', 'apropriação', 'estelionato', 'receptação', 'patrimôni', 'subtra']),
                        ('liberdade', ['ameaça', 'perseguição', 'constrangimento ilegal', 'sequestro', 'cárcere', 'violação de domicílio', 'violência psicológica', 'reiterada']),
                        ('vida', ['homicídio', 'lesão corporal', 'lesões', 'rixa', 'omissão de socorro', 'perigo', 'infanticídio', 'aborto', 'feminicídio']),
                        ('culpab', ['inimputá', 'imputabilidade', 'embriaguez', 'emoção', 'menoridade', 'culpabilidade', 'medida de segurança']),
                        ('ilicitude', ['legítima defesa', 'estado de necessidade', 'estrito cumprimento', 'exercício regular', 'excludente', 'ilicitude']),
                        ('concurso', ['concurso de pessoas', 'concurso de crimes', 'coautor', 'partícipe', 'concurso material', 'concurso formal']),
                        ('geral', ['tentativa', 'consumação', 'desistência', 'arrependimento', 'crime impossível', 'nexo', 'tipicidade'])]:
            if has(t, *pats):
                return 'DP', k
        return 'DP', 'geral'
    return 'X', 'não classificada'


out, descartes = [], collections.Counter()
for i, q in enumerate(qs):
    if q['gab'] in (None, 'Anulada'):
        descartes['anulada/sem gabarito'] += 1
        continue
    sec = q['secao'] or ''
    texto = q['enunciado'] + ' ' + ' '.join(q['alternativas'])
    if sec.startswith('HISTÓRIA E GEOGRAFIA'):
        descartes['história/geografia de outro município'] += 1
        continue
    if sec == 'LÍNGUA PORTUGUESA':
        d, k = 'LP', lp(texto, q['enunciado'])
    elif sec == 'RACIOCÍNIO LÓGICO':
        d, k = 'RLM', rlm(texto)
    elif sec == 'INFORMÁTICA':
        d, k = 'TI', ti(texto)
    else:
        d, k = especificos(texto)
    if d == 'X':
        descartes[k] += 1
        continue
    if has(texto, r'figura a seguir', r'imagem a seguir', r'observe a figura', r'gráfico a seguir', r'conforme a imagem'):
        descartes['depende de figura'] += 1
        continue
    topico = T[d][k] if d in T else ('Lei nº 9.503/1997 – Código de Trânsito Brasileiro' if d == 'CTB' else '')
    bl = ''
    m = re.search(r'(Lei (?:[Ff]ederal )?(?:Complementar )?n[º°]\s*[\d.]+/?\d*|Decreto-Lei (?:[Ff]ederal )?n[º°]\s*[\d.]+/?\d*|Constituição Federal|Código Penal)', texto)
    if m:
        bl = m.group(1)
    slug = re.sub(r'[^a-z]', '', q['municipio'].lower().replace('ô', 'o').replace('é', 'e').replace('ã', 'a'))[:10]
    out.append({
        'id': f"ig-{slug}-{q['num']:02d}", 'disciplina': DISC[d], 'sigla': d, 'topico': topico, 'tipo': 'multipla_escolha',
        'dificuldade': 'medio', 'texto_base': q['passagem'], 'enunciado': q['enunciado'],
        'alternativas': q['alternativas'], 'gabarito': q['gab'], 'base_legal': bl, 'comentario': '',
        'origem': f"Igeduc — Prefeitura de {q['municipio']} ({q['uf']}), Guarda Municipal, {q['ano']}, questão {q['num']:02d}",
        'fonte_tipo': 'prova_anterior', 'revisada': True, 'banca_estilo': 'Igeduc'})

json.dump(out, open('/home/claude/banco_provas.json', 'w'), ensure_ascii=False, indent=1)
print('aproveitadas', len(out))
print('descartes', dict(descartes))
c = collections.Counter(q['sigla'] for q in out)
print(dict(c))
c2 = collections.Counter((q['sigla'], q['topico'][:40]) for q in out)
for k, v in sorted(c2.items()):
    print(v, k)
json.dump({'T': T, 'DISC': DISC}, open('/home/claude/topicos.json', 'w'), ensure_ascii=False, indent=1)
