import asyncio, json, subprocess, sys, time, re
from playwright.async_api import async_playwright

STUB = r"""
(() => {
  const store = {};
  const snap = (path) => ({ exists: path in store, data: () => JSON.parse(JSON.stringify(store[path] || null)), id: path.split('/').pop() });
  const db = { doc: (p) => ({ get: async () => snap(p), set: async (v) => { store[p] = JSON.parse(JSON.stringify(v)); } }),
    collection: (c) => ({ orderBy(){return this}, limit(){return this}, async get(){ return {docs: Object.keys(store).filter(k=>k.startsWith(c+'/')).map(snap)} } }) };
  const user = { id: async () => 'u-teste', isOwner: async () => true };
  const sample = async (p) => ({ text: 'ok' });
  window.__calls = []; window.__ativos = 0; window.__maxAtivos = 0;
  sample.json = async (p, o) => {
    window.__calls.push(p.length);
    window.__ativos++; window.__maxAtivos = Math.max(window.__maxAtivos, window.__ativos);
    await new Promise(r => setTimeout(r, 120));
    window.__ativos--;
    if (p.includes('"questoes"')) {
      const m = p.match(/Crie (\d+) questão/); const k = m ? +m[1] : 1;
      const lp = p.includes('Disciplina: Língua Portuguesa');
      return { questoes: Array.from({length: k}, (_, i) => ({ item: i + 1, texto: lp ? 'Texto original de teste para a questão ' + (i+1) + '.' : '', enunciado: 'Questão IA ' + (i + 1) + ' (' + (p.match(/Disciplina: ([^\n.]+)/)||[])[1] + ')?', alternativas: ['Alt um', 'Alt dois', 'Alt tres', 'Alt quatro', 'Alt cinco'], gabarito: 'ABCDE'[i % 5], dificuldade: 'medio', base_legal: 'Base', comentario: 'Comentário.', armadilha: 'Armadilha.' })) };
    }
    return { regra: 'Regra.', armadilha: 'Armadilha.', reescrita: 'Reescrita.', alerta: '' };
  };
  window.claude = { use: async (n) => ({ db, user, sample }[n] || null) };
})();
"""

async def main():
    srv = subprocess.Popen([sys.executable, '-m', 'http.server', '8766'], cwd='/home/claude/site', stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(1); errs = []
    try:
      async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
        pg = await b.new_page(viewport={'width': 1280, 'height': 900})
        pg.on('pageerror', lambda e: errs.append('pageerror: ' + str(e)))
        pg.on('console', lambda m: errs.append('console: ' + m.text) if m.type == 'error' and 'favicon' not in m.text else None)
        await pg.add_init_script(STUB)
        await pg.goto('http://localhost:8766/index.html'); await pg.wait_for_timeout(2500)
        await pg.fill('#c-nome', 'Aluno IA'); await pg.check('#c-ok'); await pg.click('#fcad button[type=submit]'); await pg.wait_for_timeout(800)

        # 1) prova completa com IA a partir da tela de prova
        await pg.goto('http://localhost:8766/index.html#prova'); await pg.wait_for_timeout(800)
        await pg.click('#p-ia'); await pg.wait_for_timeout(600)
        sel = await pg.evaluate("[...document.querySelectorAll('#fia input:checked')].map(i=>i.name+'='+i.value).join(' ')")
        print('preset:', sel, '|', await pg.text_content('#ia-aviso'))
        await pg.screenshot(path='/home/claude/shots/ia_form.png', full_page=True)
        await pg.click('#ia-go'); await pg.wait_for_function("location.hash==='#prova'", timeout=30000); await pg.wait_for_timeout(500)
        s = await pg.evaluate("JSON.parse(localStorage.getItem('gcm-parnaiba-sessao'))")
        by = await pg.evaluate("Object.fromEntries(JSON.parse(localStorage.getItem('gcm-parnaiba-v1')).ia.map(q=>[q.id,q.sigla]))")
        from collections import Counter
        print('prova IA: n', len(s['ids']), 'tipo', s['tipo'], 'min', round((s['fim']-s['ini'])/60000), Counter(by[i] for i in s['ids']))
        print('chamadas:', await pg.evaluate('window.__calls.length'), 'concorrência máx:', await pg.evaluate('window.__maxAtivos'))
        print('cabeçalho:', (await pg.inner_text('#prova-box aside p'))[:80])
        await pg.screenshot(path='/home/claude/shots/ia_prova.png', full_page=False)
        # responder todas com A e entregar
        for i in range(len(s['ids'])):
            await pg.click('#prova-box .alt >> nth=0')
            if i < len(s['ids'])-1: await pg.click('#p-prox')
        await pg.click('#p-ent'); await pg.wait_for_timeout(500)
        print('resultado:', (await pg.inner_text('#prova-box h2'))[:120])
        h = await pg.evaluate("JSON.parse(localStorage.getItem('gcm-parnaiba-v1')).hist.slice(-1)[0]"); print('hist:', h['tipo'], h['nota'], h['total'], h['pmax'])

        # 2) 10 questões de uma disciplina em treino
        await pg.goto('http://localhost:8766/index.html#ia'); await pg.wait_for_timeout(600)
        await pg.check('#fia input[name=ia-n][value="10"]'); await pg.check('#fia input[name=ia-esc][value=disciplina]')
        await pg.select_option('#ia-disc', 'CTB'); await pg.check('#fia input[name=ia-modo][value=treino]')
        print('aviso 10 CTB:', await pg.text_content('#ia-aviso'))
        await pg.click('#ia-go'); await pg.wait_for_function("location.hash==='#treino'", timeout=30000); await pg.wait_for_timeout(500)
        s = await pg.evaluate("JSON.parse(localStorage.getItem('gcm-parnaiba-sessao'))")
        tops = await pg.evaluate("(()=>{const d=JSON.parse(localStorage.getItem('gcm-parnaiba-v1'));const m=Object.fromEntries(d.ia.map(q=>[q.id,q.topico]));return JSON.parse(localStorage.getItem('gcm-parnaiba-sessao')).fila.map(id=>m[id])})()")
        print('treino:', s['tipo'], len(s['fila']), s['titulo'], '| tópicos distintos:', len(set(tops)))
        await pg.click('#treino-box .alt >> nth=0'); await pg.wait_for_timeout(400)
        print('feedback:', (await pg.inner_text('#treino-box .fb'))[:90].replace('\n',' | '))

        # 3) 20 do edital simulado (proporção)
        await pg.goto('http://localhost:8766/index.html#ia'); await pg.wait_for_timeout(600)
        await pg.check('#fia input[name=ia-n][value="20"]'); await pg.check('#fia input[name=ia-esc][value=edital]'); await pg.check('#fia input[name=ia-modo][value=simulado]')
        print('aviso 20 edital:', await pg.text_content('#ia-aviso'))
        await pg.click('#ia-go'); await pg.wait_for_function("location.hash==='#prova'", timeout=30000); await pg.wait_for_timeout(500)
        s = await pg.evaluate("JSON.parse(localStorage.getItem('gcm-parnaiba-sessao'))")
        by = await pg.evaluate("Object.fromEntries(JSON.parse(localStorage.getItem('gcm-parnaiba-v1')).ia.map(q=>[q.id,q.sigla]))")
        print('simulado 20:', len(s['ids']), Counter(by[i] for i in s['ids']))
        gab = await pg.evaluate("Object.fromEntries(JSON.parse(localStorage.getItem('gcm-parnaiba-v1')).ia.map(q=>[q.id,q.gabarito]))")
        for i,id_ in enumerate(s['ids']):
            if i % 2: await pg.click(f'#prova-box .alt[data-alt="{gab[id_]}"]')
            if i < len(s['ids'])-1: await pg.click('#p-prox')
        await pg.click('#p-ent'); await pg.click('#p-ent'); await pg.wait_for_timeout(500)
        print('resultado 20:', (await pg.inner_text('#prova-box h2'))[:120], '|', (await pg.inner_text('#prova-box .card p.muted'))[:120])
        await pg.screenshot(path='/home/claude/shots/ia_res20.png', full_page=False)
        # texto de LP aparece?
        lp = await pg.evaluate("JSON.parse(localStorage.getItem('gcm-parnaiba-v1')).ia.find(q=>q.sigla==='LP')")
        print('LP texto_ia:', bool(lp and lp['texto_ia']))
        # 4) tópico sem fonte bloqueia
        await pg.goto('http://localhost:8766/index.html#ia'); await pg.wait_for_timeout(600)
        await pg.check('#fia input[name=ia-esc][value=topico]'); await pg.select_option('#ia-disc','CR'); await pg.wait_for_timeout(200)
        opts = await pg.evaluate("[...document.querySelectorAll('#ia-top option')].map(o=>o.value)")
        econ = [o for o in opts if 'econ' in o.lower()]
        if econ: await pg.select_option('#ia-top', econ[0]); print('sem fonte:', await pg.text_content('#ia-aviso'), '| botão desativado:', await pg.is_disabled('#ia-go'))
        print('guardadas:', await pg.evaluate("JSON.parse(localStorage.getItem('gcm-parnaiba-v1')).ia.length"))
        # 5) mobile
        await pg.set_viewport_size({'width':390,'height':844}); await pg.goto('http://localhost:8766/index.html#ia'); await pg.wait_for_timeout(600)
        print('mobile scrollWidth:', await pg.evaluate('document.documentElement.scrollWidth'))
        await pg.screenshot(path='/home/claude/shots/ia_mobile.png', full_page=True)
        await b.close()
    finally:
        srv.terminate()
    print('erros:', errs)
asyncio.run(main())
