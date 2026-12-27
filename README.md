# Plataforma GCM Parnaíba

Plataforma de estudo para o concurso de **Guarda Civil Municipal de Parnaíba (PI)**, Edital nº 001/2026, banca **Instituto Igeduc**. Prova objetiva em **11/04/2027**.

## Como abrir

- **GitHub Pages:** https://kl-projects-1602.github.io/plataforma-gcm-parnaiba/ (o `index.html` da raiz é o arquivo único). O progresso fica salvo no navegador de cada aluno (aba **Cadastro** no menu). O cadastro, o resultado de cada prova completa (automático) e o botão **Enviar meu progresso** (página Progresso) mandam os dados para a coordenação pelo Formspree (`https://formspree.io/f/xbdvalgj`).
- **Arquivo único:** `Plataforma-GCM-Parnaiba.html` abre direto no navegador, também sem internet. Para refazê-lo depois de mudar a pasta `plataforma/`: `python3 scripts/build_standalone.py plataforma/ Plataforma-GCM-Parnaiba.html` e copie para `index.html`.
- **Versão com cadastro na conta e IA:** a mesma página, aberta como artefato no Claude, salva o progresso na conta de cada pessoa, mostra o painel da turma à administradora e gera questões com IA. Lá o Formspree não é usado.
- **Pasta `plataforma/`:** `index.html` carrega `banco.json`, `edital.json` e `leis.json` (também servida pelo Pages em `/plataforma/`).

A geração de questões por IA só existe dentro do Claude. No GitHub Pages e no arquivo único, a mesma aba monta as 10, 20 ou 60 questões com o banco. O plano gratuito do Formspree recebe 50 envios por mês.

## O que tem

| Modo | O que faz |
|---|---|
| Prova completa | 60 questões de 5 alternativas na ordem do caderno Igeduc, 4 horas, cartão-resposta, marcação de dúvida, nota pelos pesos do edital e eliminação abaixo de 60 pontos |
| Treino | Correção imediata em dois níveis, à escolha: **Simples** (resultado, regra com a norma, armadilha e reescrita) ou **Completo** (por que a correta está certa, o erro de cada alternativa, a armadilha, a dica e o peso no edital); filtros por disciplina, tópico do Anexo II, origem, dificuldade; rodada de metade do conjunto |
| Jogo do Milhão | 16 perguntas de R$ 1 mil a R$ 1 milhão, ajudas (eliminar 2, colegas, dica da lei, 3 pulos), ranking da turma |
| Fechar o edital | Cronograma diário de 04/01/2027 a 04/04/2027 (ajustável), dois tópicos por dia, missão de X questões, calendário e % do edital fechado |
| Questões com IA | 10, 20 ou 60 questões: edital completo (na proporção da prova; 60 = prova completa com nota pelos pesos), uma disciplina ou um tópico; responde em treino ou em simulado cronometrado. Dentro do Claude, a IA escreve questões novas no estilo Igeduc (em Legislação Municipal e Conhecimentos Regionais só usa o texto oficial carregado). No GitHub Pages, monta a sessão com o banco, priorizando as que o aluno ainda não viu |
| Explicações | Uma página por questão respondida, com a explicação completa; lista com filtro das que o aluno errou |
| Meu progresso | Acerto por disciplina, tópicos fracos, notas das provas, revisão das erradas, backup |
| Leis de Parnaíba | Textos lidos em fontes oficiais e lista do que não foi localizado |

## Formato do edital (item 3.1.3)

| Disciplina | Questões | Valor | Pontos |
|---|---|---|---|
| Língua Portuguesa | 10 | 1,5 | 15 |
| Raciocínio Lógico e Matemático | 5 | 1 | 5 |
| Conhecimentos de TI e Comunicação | 5 | 1 | 5 |
| Conhecimentos Regionais de Parnaíba | 5 | 1 | 5 |
| Legislação Municipal | 5 | 1 | 5 |
| Legislação de Trânsito | 10 | 2,5 | 25 |
| Direito Administrativo | 5 | 1,5 | 7,5 |
| Direito Constitucional | 5 | 2,5 | 12,5 |
| Direito Penal | 5 | 2,5 | 12,5 |
| Direitos Humanos | 5 | 1,5 | 7,5 |

Eliminação: menos de 60 pontos. Desempate: idoso, nota em Trânsito, idade, jurado, sorteio.

## Banco de questões (737)

- **331 de provas reais da Igeduc** (Guarda Municipal, 2026): Altos (PI), Campo Alegre (AL), Jucurutu (RN), Porto Calvo (AL), Tamandaré (PE), Teotônio Vilela (AL) e Trindade (PE), com gabarito oficial. Todas têm comentário, armadilha e explicação de cada alternativa, escritos por IA e sem revisão humana (`comentario_ia: true`), em `dados/autorais/coment_<prova>.py`. Ficaram de fora questões de história e geografia de outros municípios, do SUSP, anuladas e de matéria que não consta do Anexo II (crimes contra a honra, direito autoral, respeito aos mortos, Estado Democrático de Direito). Provas de certo/errado e de 4 alternativas não seguem o formato do edital.
- **406 autorais** (`revisada: false`): 390 escritas na montagem da plataforma e 16 do banco inicial. **Não as trate como oficiais antes de revisão humana.**
- Todos os 110 tópicos do Anexo II têm pelo menos 5 questões.
- As 737 questões trazem a explicação de cada alternativa (`porque`), usada no feedback completo e na página Explicações. As das 160 autorais mais antigas estão em `dados/autorais/porque_antigas.py`.
- A questão `pl-dp-0003` (art. 24-A da Lei Maria da Penha) foi atualizada para a pena dada pela Lei nº 14.994/2024 (reclusão de 2 a 5 anos e multa).

Extração das provas: `scripts/parse_provas.py` lê cada coluna do PDF com `pdftotext -layout`. A versão anterior embaralhava a ordem das palavras em 44 questões e cortava a alternativa E em 14; `scripts/conferir_extracao.py` compara cada questão com uma segunda leitura do PDF. Na leitura questão a questão, 65 tiveram o tópico corrigido e uma recebeu a tabela que estava em imagem no caderno (Porto Calvo, questão 15).

Cada questão tem disciplina e tópico literal do Anexo II.

### Adicionar questões

Inclua objetos em `plataforma/banco.json` (lista `questoes`):

```json
{
  "id": "au-ctb-100",
  "disciplina": "Legislação de Trânsito", "sigla": "CTB",
  "topico": "Crimes de trânsito (arts. 291 a 312-B)",
  "tipo": "multipla_escolha", "dificuldade": "medio",
  "texto": "", "enunciado": "...",
  "alternativas": ["...", "...", "...", "...", "..."],
  "gabarito": "C", "base_legal": "CTB, art. 302",
  "comentario": "2 a 4 frases com a regra.", "armadilha": "O que torna as erradas atraentes.",
  "origem": "Autoral", "fonte_tipo": "autoral", "revisada": false, "banca_estilo": "Igeduc"
}
```

Ou edite os arquivos em `dados/autorais/` e rode `python3 scripts/build_banco.py`.

## Legislação municipal

Lidas: Lei Orgânica (compêndio do TCE-PI), Lei nº 1.989/2003, Lei nº 1.872/2002, LCs nº 010/2017, 014/2017, 020/2018, 048/2020, 053/2021 e 096/2025, Lei nº 3.480/2019 e Lei nº 4.054/2025 (publicadas pela Igeduc na página do concurso). As LCs vieram em PDF escaneado e foram lidas por OCR: confira no original antes de citar.

Não localizadas: **Lei nº 1.366/1992 (Estatuto dos Servidores)**, o texto original da LC nº 023/2013 e a Lei nº 2.681/2012. Pedir à Prefeitura ou à Câmara pela Lei de Acesso à Informação.

## Cuidados

- Questões de provas da Igeduc foram fornecidas pela usuária para estudo pessoal. Mantenha o repositório privado se não tiver certeza sobre o uso público desse material.
- Legislação considerada até a publicação do edital (30/11/2026). Confira alterações posteriores.
- Questões geradas por IA aparecem marcadas e sem revisão humana.
