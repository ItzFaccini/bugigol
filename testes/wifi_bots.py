"""Partidas pela mesma rede Wi-Fi entre dois celulares de mentira. A parte nativa (Lan.java) é trocada por uma rede simulada aqui."""
import asyncio, json, itertools
from playwright.async_api import async_playwright
from pathlib import Path
U=(Path(__file__).resolve().parent.parent/'docs/index.html').as_uri()
H="{const d=dropItem;window.dropItem=(g,r)=>{window.GG=g;return d(g,r)}};0"
NATIVO = """const E={};window.CHEGA=(t,q)=>E[t]?.(q);const N=(f,q)=>window.NATIVO(JSON.stringify([f,q||{}])).then(r=>{r=JSON.parse(r);if(r.erro)throw Error(r.erro);return r});
window.Capacitor={isNativePlatform:()=>true,Plugins:{App:{addListener(){},minimizeApp(){}},Casa:{corte:async()=>({l:0,r:0}),addListener(){},compartilharTexto:async()=>{}},Lan:{addListener:(t,f)=>{E[t]=f},...Object.fromEntries('enderecos abrir procurar chamar mandar desligar fechar'.split(' ').map(f=>[f,q=>N(f,q)]))}}};"""
APARELHOS = {}  # ip -> aparelho
class Aparelho:
    def __init__(s, ip): s.ip, s.cartaz, s.pg, s.con, s.n, s.fila = ip, None, None, {}, itertools.count(1), asyncio.Queue(); APARELHOS[ip] = s; asyncio.create_task(s.entrega())
    async def entrega(s):
        while True:
            t, q, pg = await s.fila.get(); await asyncio.sleep(.01)
            if s.pg is pg:
                try: await pg.evaluate("([t,q])=>window.CHEGA?.(t,q)", [t, q])
                except Exception: pass
    def solta(s, c):
        if c in s.con:
            o, d = s.con.pop(c); s.fila.put_nowait(('caiu', {'de': c}, s.pg))
            if d in o.con: o.solta(d)
    def morre(s): s.cartaz = None; [s.solta(c) for c in list(s.con)]
    async def nativo(s, txt):
        f, q = json.loads(txt); r = {}
        if f == 'enderecos': r = {'l': [s.ip]}
        elif f == 'abrir': s.cartaz = q['cartaz']
        elif f == 'procurar': await asyncio.sleep(.2); r = {'l': [{'ip': a.ip, 'cartaz': a.cartaz} for a in APARELHOS.values() if a.cartaz and a is not s]}
        elif f == 'chamar':
            o = APARELHOS.get(q['ip'])
            if not o or not o.cartaz: return '{"erro":"chamar"}'
            a, b = next(s.n), next(o.n); s.con[a] = (o, b); o.con[b] = (s, a); r = {'de': a}
        elif f == 'mandar':
            if q['para'] in s.con: o, d = s.con[q['para']]; o.fila.put_nowait(('linha', {'de': d, 't': q['t']}, o.pg))
        elif f == 'desligar': s.solta(q['para'])
        elif f == 'fechar': s.morre()
        return json.dumps(r)
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome')
        async def jogo(n):
            async def nova(uid,ip):
                ctx=await b.new_context(viewport={'width':800,'height':500});ap=Aparelho(ip);await ctx.expose_function('NATIVO',ap.nativo);await ctx.add_init_script(NATIVO)
                pg=await ctx.new_page();ap.pg=pg;pg.ap=ap;pg.on('pageerror',lambda e:print(uid,'ERRO',e));await pg.goto(U,wait_until='domcontentloaded');await pg.wait_for_timeout(200);await pg.evaluate(H);return pg
            A=await nova(f'a{n}',f'192.168.{n}.{20+n}');await A.click('text=Jogar em LAN');await A.click('#c0');await A.wait_for_selector('#card .code');c=await A.inner_text('#card .code')
            B=await nova(f'b{n}',f'192.168.{n}.{120+n}');await B.click('text=Jogar em LAN')
            if n%2:await B.click(f'text=Entrar na sala {c}')
            else:await B.click('#c1');await B.fill('#cod',c);await B.click('#c0')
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
                        if i==recarga%2 and recarga<3 and t>30*(recarga+1):
                            recarga+=1;pg.ap.morre();await pg.goto(U,wait_until='domcontentloaded');await pg.wait_for_timeout(200);await pg.evaluate(H);await pg.click('text=Voltar à sala');await pg.wait_for_timeout(500)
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
