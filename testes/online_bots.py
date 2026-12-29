import asyncio
from playwright.async_api import async_playwright
H="{const d=dropItem;window.dropItem=(g,r)=>{window.GG=g;return d(g,r)}};0"
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome')
        async def jogo(n):
            async def nova(uid,url='http://localhost:8080/'):
                ctx=await b.new_context(viewport={'width':800,'height':500});await ctx.add_init_script(f"window.TESTE_ONLINE={{port:5055,uid:'{uid}'}}")
                pg=await ctx.new_page();pg.on('pageerror',lambda e:print(uid,'ERRO',e));await pg.goto(url,wait_until='domcontentloaded');await pg.wait_for_timeout(200);await pg.evaluate(H);return pg
            A=await nova(f'a{n}');await A.click('text=Jogar online');await A.click('text=Criar sala');await A.wait_for_selector('#card .code');c=await A.inner_text('#card .code')
            B=await nova(f'b{n}','http://localhost:8080/?sala='+c);await B.click('#c0')
            for pg in (A,B):await pg.wait_for_selector('#prazo');await pg.click('#c0')
            await B.wait_for_timeout(800)
            tit=[];pod=0;recarga=0;voltas=0
            for t in range(1500):
                for i,pg in enumerate((A,B)):
                    if await pg.is_visible('#ok'):
                        pod+=await pg.evaluate(f"()=>{{const m=botPlan(GG,{i},1);for(let k={i*4};k<{i*4+4};k++)GG.aims[k]=m.a[k];GG.use[{i}]=m.use;return m.use?1:0}}")
                        await pg.click('#ok')
                        if t%5==0 and await pg.is_visible('#undo'):
                            try:
                                await pg.click('#undo',timeout=400);await pg.wait_for_timeout(150);voltas+=await pg.is_visible('#ok')
                                if await pg.is_visible('#ok'):await pg.click('#ok')
                            except Exception:pass
                        r=await pg.inner_text('#round')
                        if i and recarga<2 and t>40*(recarga+1):
                            recarga+=1;await pg.goto('http://localhost:8080/',wait_until='domcontentloaded');await pg.wait_for_timeout(200);await pg.evaluate(H);await pg.click('#c0');await pg.wait_for_timeout(500)
                    elif await pg.is_visible('#over') and await pg.locator('#card h2').count():
                        x=await pg.inner_text('#card h2')
                        if i==0 and (not tit or tit[-1]!=x+await pg.inner_text('#card p')):tit.append(x+await pg.inner_text('#card p'))
                fa,fb=[(await pg.inner_text('#card h2')) if await pg.is_visible('#over') and await pg.locator('#card h2').count() else '' for pg in(A,B)]
                if 'desenc' in fa+fb:print(n,'DESENCONTRO');break
                if any(k in fa for k in('Você','Empate')) and any(k in fb for k in('Você','Empate')):
                    pa,pb=[await pg.inner_text('#card p') for pg in(A,B)];print(n,fa,'|',fb,'|',pa,pa==pb,'| gols:',len(tit)-1,'poderes',pod,'recargas',recarga,'voltas',voltas)
                    # um assiste aos gols enquanto o outro pede revanche; depois os dois voltam para o jogo
                    if await A.locator('text=Ver replays').count():
                        await A.click('text=Ver replays');k=[await pg.evaluate("GG.plays.length+' '+GG.skin+' '+GG.room") for pg in(A,B)];await A.click('[data-v="0"]');await B.click('text=Revanche');await A.wait_for_timeout(1500);await A.click('#stop')
                        await A.wait_for_selector('#rv');await A.click('#card >> text=Voltar');await A.click('#c0');await A.wait_for_selector('#prazo');await B.wait_for_selector('#prazo');await A.click('#c0');await B.click('#c0');await A.wait_for_timeout(1500);print(n,'iguais' if k[0]==k[1] else 'DIFERENTES',k[0],'revanche:',await A.evaluate("GG.skin+' '+GG.room")==await B.evaluate("GG.skin+' '+GG.room"),await A.evaluate("GG.skin+' '+GG.room"),[await pg.inner_text('#round')+' '+await pg.inner_text('#s0')+'x'+await pg.inner_text('#s1') for pg in(A,B)])
                    break
                await A.wait_for_timeout(120)
            else:print(n,'nao acabou',await A.inner_text('#msg'),await B.inner_text('#msg'))
        await asyncio.gather(*[jogo(i) for i in range(4)]);await b.close()
asyncio.run(main())
