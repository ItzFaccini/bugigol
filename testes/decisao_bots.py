# Os 60 segundos para escolher antes de uma partida em rede. Ligue antes o banco_simulado.js.
import asyncio,json,sys
from playwright.async_api import async_playwright
FOTO=sys.argv[1] if len(sys.argv)>1 else ''
H="{const d=dropItem;window.dropItem=(g,r)=>{window.GG=g;return d(g,r)}};0"
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome');erros=[]
        async def escolhe(pg,k,v): # seletor de setas: anda até o item
            for _ in range(20):
                if await pg.get_attribute(f'[data-sel="{k}"]','data-v')==v:return
                await pg.click(f'[data-sel="{k}"] [data-d="1"]')
            raise Exception(f'não achei {k} {v}')
        def ok(n,v,x=''):print('ok' if v else 'FALHOU',n,x if not v else '');v or erros.append(n)
        async def nova(uid,url='',tem=None,decide=0,w=891,h=412):
            col=json.dumps(json.dumps({'v':1,'tem':tem or [],'vit':{},'vale':0}))
            ctx=await b.new_context(viewport={'width':w,'height':h});await ctx.add_init_script(f"window.TESTE_ONLINE={{port:5055,uid:'{uid}',decide:{decide}}};localStorage.setItem('peteleco-colecao',{col})")
            pg=await ctx.new_page();pg.uid=uid;pg.on('pageerror',lambda e:(erros.append(str(e)),print(uid,'ERRO',e)));await pg.goto('http://localhost:8080/'+url,wait_until='domcontentloaded');await pg.wait_for_timeout(200);await pg.evaluate(H);return pg
        async def ate(pg,js,t=15):
            try:await pg.wait_for_function(js,timeout=t*1000);return True
            except Exception:return False
        cartao=lambda pg:pg.inner_text('#card');jogo="document.getElementById('over').hidden&&!!window.GG&&GG.phase==='plan'"
        async def sala(a,bb,**k):
            A=await nova(a,**k);await A.click('text=Jogar online');await A.click('text=Criar sala');await A.wait_for_selector('#card .code');c=await A.inner_text('#card .code')
            k.pop('tem',None);B=await nova(bb,'?sala='+c,tem=['gar-campo','qua-bola'],**k);await B.click('#c0')
            ok('os dois caem na escolha',await ate(A,"!!document.querySelector('#prazo')") and await ate(B,"!!document.querySelector('#prazo')"),await cartao(B));return A,B
        dados=lambda pg:pg.evaluate("JSON.stringify([GG.skin,GG.room,GG.bola||'',GG.form,GG.team,GG.timed])")
        foto=lambda pg,n:pg.screenshot(path=f'{FOTO}/{n}.png') if FOTO else asyncio.sleep(0)
        A,B=await sala('a','b',tem=['jar-campo','sal-bola']);await A.wait_for_timeout(500)
        ta,tb=await cartao(A),await cartao(B);ok('um tem o campo, o outro a bola',('Campo que você leva' in ta)!=('Campo que você leva' in tb) and ('Bola que você leva' in ta)!=('Bola que você leva' in tb),[ta,tb]);await foto(A,'dono');await foto(B,'convidado')
        acampo='Campo que' in ta
        for pg in (A,B):ok('botão Pronto à vista',await pg.evaluate("document.getElementById('c0').getBoundingClientRect().bottom<=innerHeight"));await pg.wait_for_timeout(50)
        await escolhe(A,'time','jar1');await A.click('[data-sel="time"] [data-d="1"]');ok('dá a volta na lista',await A.get_attribute('[data-sel="time"]','data-v')=='');await foto(A,'setas')
        await escolhe(A,'time','qua1');await A.click('#fm [data-v=ata]');await escolhe(A,'campo' if acampo else 'bola','jar' if acampo else 'sal');await A.uncheck('#timed')
        await escolhe(B,'time','esc0');await escolhe(B,'bola' if acampo else 'campo','qua' if acampo else 'gar')
        await A.click('#c0');ok('A espera',await ate(A,"/Tudo pronto/.test(document.getElementById('card').innerText)"));ok('B sabe que A está pronto',await ate(B,"/já está pronto/.test(document.getElementById('card').innerText)"));await foto(A,'pronto')
        ok('B não vê o que A escolheu',await B.evaluate("Online.plan('0_0',0).then(()=>false,()=>true)"))
        await A.click('#c0');ok('A muda de ideia',await ate(A,"!!document.querySelector('.campo')"));await A.click('#fm [data-v=ret]')
        await B.goto('http://localhost:8080/',wait_until='domcontentloaded');await B.evaluate(H);await B.wait_for_timeout(600);await B.click('text=Voltar à sala');ok('B fechou e voltou à escolha',await ate(B,"!!document.querySelector('.campo')"),await cartao(B))
        await B.click('#c0');await A.wait_for_timeout(500);await A.click('#c0');ok('começou',await ate(A,jogo) and await ate(B,jogo))
        da,db=await dados(A),await dados(B);print('  ',da);ok('igual nos dois',da==db,db);d=json.loads(da);ok('valeu o que escolheram',d[0]==['qua1','esc0'] and d[1:3]==(['jar','qua'] if acampo else ['gar','sal']) and d[3][0]=='ret' and d[5] is False,d);await foto(A,'partida')
        # volta no meio da partida com as mesmas escolhas, e revanche com outra etapa
        await B.goto('http://localhost:8080/',wait_until='domcontentloaded');await B.evaluate(H);await B.wait_for_timeout(600);await B.click('text=Voltar à sala');ok('B volta à partida igual',await ate(B,jogo) and await dados(B)==da,await dados(B))
        for pg in (A,B):await pg.evaluate("()=>{GG.score=[2,0];GG.round=25;GG.aims=GG.aims.map(()=>null);document.getElementById('ok').click()}")
        for pg in (A,B):ok('fim',await ate(pg,"/Revanche/.test(document.getElementById('card').innerText)&&!document.getElementById('over').hidden",25));await pg.click('#c0')
        ok('revanche também dá tempo de escolher',await ate(A,"!!document.querySelector('#prazo')") and await ate(B,"!!document.querySelector('#prazo')"),[await cartao(A),await cartao(B),await B.evaluate("document.getElementById('over').hidden+' '+GG.phase+' '+GG.score")]);tc=await cartao(A);ok('trocou quem escolhe o campo',('Campo que' in tc)!=acampo,tc)
        await B.click('text=Sair');ok('B saiu: A é avisado',await ate(A,"/adversário saiu/.test(document.getElementById('card').innerText)"),await cartao(A))
        for pg in (A,B):await pg.context.close()
        # ninguém toca em nada: o tempo acaba e a partida começa
        A,B=await sala('c','d',decide=6000,w=640,h=360);await A.wait_for_timeout(600);await foto(A,'pequeno');await A.wait_for_timeout(2000);await A.click('#fm [data-v=ata]');ok('acabou o tempo: começa sozinho',await ate(A,jogo,10) and await ate(B,jogo,10));ok('com o que estava marcado',json.loads(await dados(B))[3][0]=='ata' and await dados(A)==await dados(B),await dados(B))
        for pg in (A,B):await pg.context.close()
        if FOTO:
            for i,(w,h) in enumerate(((1366,650),(390,844),(740,360))):
                A,B=await sala(f'f{i}',f'g{i}',w=w,h=h,tem=['jar-campo','sal-bola','qua-campo','qua-bola']);await A.wait_for_timeout(700);await foto(A,f'{w}');[await pg.context.close() for pg in (A,B)]
        print('PROBLEMAS:',erros or 'nenhum');await b.close()
asyncio.run(main())
