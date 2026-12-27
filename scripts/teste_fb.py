import asyncio, json, subprocess, sys, time
from collections import Counter
from playwright.async_api import async_playwright
U='http://localhost:8767/index.html'
async def main():
    srv = subprocess.Popen([sys.executable, '-m', 'http.server', '8767'], cwd='/tmp/pages', stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(1); errs=[]; posts=[]
    try:
      async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
        ctx = await b.new_context(viewport={'width':390,'height':800}, device_scale_factor=2, is_mobile=True, has_touch=True)
        pg = await ctx.new_page()
        pg.on('pageerror', lambda e: errs.append('pageerror: '+str(e)))
        pg.on('console', lambda m: errs.append('console: '+m.text) if m.type=='error' and 'favicon' not in m.text else None)
        async def fs(route):
            posts.append(json.loads(route.request.post_data or '{}')); await route.fulfill(status=200, content_type='application/json', body='{"ok":true}')
        await pg.route('https://formspree.io/**', fs)
        await pg.goto(U); await pg.wait_for_timeout(2000)
        await pg.fill('#c-nome','Aluno Teste'); await pg.check('#c-ok'); await pg.click('#fcad button[type=submit]'); await pg.wait_for_timeout(800)
        sw = lambda: pg.evaluate('document.documentElement.scrollWidth')
        async def by(): return await pg.evaluate("(()=>{const d=JSON.parse(document.getElementById('d-banco').textContent);return Object.fromEntries(d.questoes.map(q=>[q.id,[q.sigla,q.gabarito,q.topico,!!q.porque,!!q.comentario]]))})()")
        B = await by()
        # --- IA no modo Pages: montar com o banco
        await pg.goto(U+'#ia'); await pg.wait_for_timeout(600)
        print('IA botão:', (await pg.inner_text('#ia-go')).strip(), '| desabilitado:', await pg.is_disabled('#ia-go'), '| aviso:', (await pg.text_content('#ia-aviso'))[:120])
        await pg.screenshot(path='shots/fb_ia_pages.png', full_page=True)
        # 10 de CTB, treino
        await pg.check('input[name=ia-n][value="10"]'); await pg.check('input[name=ia-esc][value=disciplina]'); await pg.wait_for_timeout(200)
        await pg.select_option('#ia-disc','CTB'); await pg.check('input[name=ia-modo][value=treino]'); await pg.wait_for_timeout(200)
        print('aviso CTB:', await pg.text_content('#ia-aviso'))
        await pg.click('#ia-go'); await pg.wait_for_function("location.hash==='#treino'", timeout=15000); await pg.wait_for_timeout(500)
        s = await pg.evaluate("JSON.parse(localStorage.getItem('gcm-parnaiba-sessao'))")
        print('treino do banco:', len(s['fila']), Counter(B[i][0] for i in s['fila']), 'tópicos distintos', len(set(B[i][2] for i in s['fila'])))
        # responder errado a 1ª
        qid = s['fila'][0]; gab = B[qid][1]; errada = 'A' if gab!='A' else 'B'
        await pg.click(f'#treino-box .alt[data-alt="{errada}"]'); await pg.wait_for_timeout(300)
        fb = await pg.inner_text('#treino-box .fb')
        print('modo padrão completo? ', 'Alternativa por alternativa' in fb, '| linhas pq:', await pg.locator('#treino-box .fb .pq').count(), '| tem porque:', B[qid][3])
        print('--- feedback completo (início) ---\n'+fb[:900])
        await pg.screenshot(path='shots/fb_completo.png', full_page=True); print('scrollWidth', await sw())
        # alternar para simples
        await pg.click('#treino-box [data-fb=simples]'); await pg.wait_for_timeout(300)
        fb2 = await pg.inner_text('#treino-box .fb')
        print('simples: tem "A regra":', 'A REGRA' in fb2.upper(), '| sem linhas pq:', await pg.locator('#treino-box .fb .pq').count(), '| botão completa:', await pg.locator('#treino-box .fb .fb-full').count())
        await pg.screenshot(path='shots/fb_simples.png', full_page=True)
        # abrir página de explicação
        await pg.click('#treino-box .fb .fb-full'); await pg.wait_for_timeout(500)
        print('hash:', await pg.evaluate('location.hash'), '| pq na página:', await pg.locator('#exp-box .pq').count(), '| sua resposta marcada:', await pg.locator('#exp-box .pq.no').count())
        await pg.screenshot(path='shots/fb_pagina.png', full_page=True); print('scrollWidth', await sw())
        await pg.click('#e-volta'); await pg.wait_for_timeout(500)
        print('voltou:', await pg.evaluate('location.hash'), '| resposta preservada:', await pg.locator('#treino-box .alt.no').count()==1, '| modo ainda simples:', await pg.get_attribute('#treino-box [data-fb=simples]','aria-pressed'))
        # próxima, acertar
        await pg.click('#t-prox'); await pg.wait_for_timeout(300)
        qid2 = s['fila'][1]; await pg.click(f'#treino-box .alt[data-alt="{B[qid2][1]}"]'); await pg.wait_for_timeout(300)
        print('acerto:', (await pg.inner_text('#treino-box .fb .res')))
        await pg.click('#treino-box [data-fb=completo]'); await pg.wait_for_timeout(300)
        await pg.screenshot(path='shots/fb_completo_acerto.png', full_page=True)
        # lista de explicações
        await pg.goto(U+'#explicacao'); await pg.wait_for_timeout(500)
        print('lista explicações:', await pg.locator('#exp-box .explista a').count())
        await pg.click('#exp-box [data-so=erradas]'); await pg.wait_for_timeout(300)
        print('só erradas:', await pg.locator('#exp-box .explista a').count())
        await pg.screenshot(path='shots/fb_lista.png', full_page=True)
        await pg.click('#exp-box .explista a'); await pg.wait_for_timeout(500)
        print('abriu:', await pg.evaluate('location.hash'))
        await pg.click('#exp-box .fb-top'); await pg.wait_for_timeout(500)
        s2 = await pg.evaluate("JSON.parse(localStorage.getItem('gcm-parnaiba-sessao'))")
        print('treino do tópico:', await pg.evaluate('location.hash'), len(s2['fila']), set(B[i][2] for i in s2['fila']))
        # IA tópico LP antes zerado
        await pg.goto(U+'#ia'); await pg.wait_for_timeout(500)
        await pg.check('input[name=ia-n][value="20"]'); await pg.check('input[name=ia-esc][value=topico]'); await pg.wait_for_timeout(200)
        await pg.select_option('#ia-disc','LP'); await pg.wait_for_timeout(200)
        opts = await pg.evaluate("[...document.querySelector('#ia-top').options].map(o=>o.value)")
        alvo = [o for o in opts if 'tipos e gêneros' in o][0]
        await pg.select_option('#ia-top', alvo); await pg.wait_for_timeout(200)
        print('LP tópico:', alvo[:50], '|', await pg.text_content('#ia-aviso'), '| desabilitado:', await pg.is_disabled('#ia-go'))
        # todos os tópicos de todas as disciplinas habilitados?
        ruins = await pg.evaluate("""(()=>{const out=[];const d=document.querySelector('#ia-disc'),t=document.querySelector('#ia-top');
          for(const o of d.options){d.value=o.value;d.dispatchEvent(new Event('change',{bubbles:true}));for(const x of document.querySelector('#ia-top').options){const tt=document.querySelector('#ia-top');tt.value=x.value;tt.dispatchEvent(new Event('change',{bubbles:true}));if(document.querySelector('#ia-go').disabled)out.push(o.value+': '+x.value.slice(0,60))}}return out})()""")
        print('tópicos com botão desabilitado:', ruins)
        # 60 edital simulado
        await pg.goto(U+'#ia'); await pg.wait_for_timeout(400)
        await pg.check('input[name=ia-n][value="60"]'); await pg.check('input[name=ia-esc][value=edital]'); await pg.check('input[name=ia-modo][value=simulado]'); await pg.wait_for_timeout(200)
        print('aviso 60:', await pg.text_content('#ia-aviso'))
        await pg.click('#ia-go'); await pg.wait_for_function("location.hash==='#prova'", timeout=15000); await pg.wait_for_timeout(500)
        s3 = await pg.evaluate("JSON.parse(localStorage.getItem('gcm-parnaiba-sessao'))")
        print('simulado 60:', len(s3['ids']), dict(Counter(B[i][0] for i in s3['ids'])), 'min', round((s3['fim']-s3['ini'])/60000))
        for i in range(len(s3['ids'])):
            await pg.click('#prova-box .alt >> nth=2')
            if i < len(s3['ids'])-1: await pg.click('#p-prox')
        await pg.click('#p-ent'); await pg.wait_for_timeout(400)
        if await pg.locator('#p-conf').count(): await pg.click('#p-conf')
        await pg.wait_for_timeout(800)
        print('resultado:', (await pg.inner_text('#prova-box'))[:260].replace('\n',' | '))
        await pg.screenshot(path='shots/fb_resultado.png', full_page=False)
        print('fb-full no gabarito comentado:', await pg.locator('#prova-box .fb-full').count())
        # varredura de telas no celular
        for v in ['inicio','prova','treino','milhao','edital','ia','progresso','explicacao','leis','cadastro']:
            await pg.goto(U+'#'+v); await pg.wait_for_timeout(500)
            w = await sw(); print(f'{v}: scrollWidth {w}', '' if w<=390 else '  <<< estoura')
        print('envios formspree:', len(posts), [ (x.get('_subject') or x.get('assunto') or list(x.keys())[:3]) for x in posts])
        print('erros:', errs)
        await b.close()
    finally:
        srv.terminate()
asyncio.run(main())
