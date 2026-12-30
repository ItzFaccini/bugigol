"""Abre o app num celular virtual e confere o que só existe no app: tela cheia, botão voltar, vídeo na galeria,
compartilhar, sala online e jogo sem internet. Roda no GitHub (.github/workflows/app.yml)."""
import json, os, re, subprocess, sys, time, urllib.request
import websocket

PKG = 'com.bugigol.jogo.teste'
os.makedirs('fotos', exist_ok=True)
falhas = []


def adb(*a, bruto=False):
    r = subprocess.run(['adb', *a], capture_output=True)
    return r.stdout if bruto else r.stdout.decode(errors='replace').strip()


def foto(nome):
    open(f'fotos/{nome}.png', 'wb').write(adb('exec-out', 'screencap', '-p', bruto=True))


def confere(nome, ok, extra=''):
    print('OK   ' if ok else 'FALHA', nome, extra, flush=True)
    if not ok:
        falhas.append(nome)
        foto('falha-' + re.sub(r'\W+', '-', nome))


class Pagina:
    def __init__(self):
        for _ in range(60):
            try:
                pid = adb('shell', 'pidof', PKG).split()[0]
                adb('forward', 'tcp:9222', f'localabstract:webview_devtools_remote_{pid}')
                p = [x for x in json.load(urllib.request.urlopen('http://localhost:9222/json', timeout=5)) if x['type'] == 'page'][0]
                self.ws = websocket.create_connection(p['webSocketDebuggerUrl'], timeout=120, suppress_origin=True)
                self.n = 0
                if self.js("document.readyState==='complete'&&!!document.querySelector('#card button')"):
                    return
            except Exception as e:
                erro = e
            time.sleep(2)
        raise SystemExit(f'o app não abriu: {erro}')

    def js(self, codigo):
        self.n += 1
        self.ws.send(json.dumps({'id': self.n, 'method': 'Runtime.evaluate', 'params': {'expression': codigo, 'awaitPromise': True, 'returnByValue': True, 'userGesture': True}}))
        while True:
            m = json.loads(self.ws.recv())
            if m.get('id') == self.n:
                r = m['result']
                if 'exceptionDetails' in r:
                    raise RuntimeError(json.dumps(r['exceptionDetails'])[:500])
                return r['result'].get('value')

    def toca(self, texto):
        return self.js(f"(()=>{{const b=[...document.querySelectorAll('#card button')].find(b=>b.textContent.includes({json.dumps(texto)}));b?.click();return !!b}})()")

    def espera(self, cond, s=60):
        fim = time.time() + s
        while time.time() < fim:
            if self.js(cond):
                return True
            time.sleep(.5)
        return False


ABERTO = "!document.getElementById('over').hidden"
CARTAO = "document.getElementById('card').innerText"
LETRAS = "(async()=>{const a=await Promise.all(['20px \"Lilita One\"','20px Figtree','700 20px Figtree'].map(f=>document.fonts.load(f)));return a.every(x=>x.length&&x[0].status==='loaded')})()"
# o celular virtual não tem placa de vídeo: o vídeo de teste é pequeno e curto, mas passa por todo o caminho de verdade
VIDEO_CURTO = "(()=>{const m=Video.make;Video.make=o=>{const k=document.createElement('canvas');k.width=360;k.height=640;const x=k.getContext('2d');let t0=performance.now(),d=0;return m({...o,w:360,h:640,frames:Math.min(o.frames,12),paint:i=>{const a=performance.now();x.drawImage(o.paint(i),0,0,360,640);d+=performance.now()-a;window.TEMPO=`desenho ${Math.round(d/(i+1))} ms, total ${Math.round((performance.now()-t0)/(i+1))} ms por quadro`;return k}})}})()"


def abre():
    adb('shell', 'am', 'force-stop', PKG)
    adb('shell', 'am', 'start', '-W', '-n', f'{PKG}/com.itzfaccini.housefc.MainActivity')
    return Pagina()


adb('install', '-r', 'app/bugigol-teste.apk')
adb('logcat', '-c')
adb('shell', 'settings', 'put', 'secure', 'immersive_mode_confirmations', 'confirmed') # sem isto, o aviso de tela cheia do Android cobre o jogo e engole os toques
p = abre()
time.sleep(4)
foto('1-inicio')
print(p.js("navigator.userAgent"), p.js("[innerWidth,innerHeight,devicePixelRatio,screen.height].join()"))
p.js("window.ERROS=[];addEventListener('error',e=>ERROS.push(e.message));addEventListener('unhandledrejection',e=>ERROS.push(String(e.reason)));0")
confere('reconhece que está no app', p.js('App.on'))
confere('letras do jogo', p.js(LETRAS))
corte = p.js('[App.corte.l,App.corte.r,innerWidth,innerHeight].join()'); print('espaço da câmera e tela:', corte)
tela = [int(x) for x in re.findall(r'(\d+)x(\d+)', adb('shell', 'wm', 'size'))[-1]]
confere('deitado e até a borda', p.js('innerWidth>innerHeight') and abs(p.js('innerWidth*devicePixelRatio') - max(tela)) < 8, corte)
print('video:', p.js("(async()=>{const o=[];for(const c of ['avc1.640028','avc1.4d0028','avc1.42001f'])try{o.push(c+' '+(await VideoEncoder.isConfigSupported({codec:c,width:1080,height:1920,bitrate:6e6,framerate:30})).supported)}catch(e){o.push(c+' '+e)}try{o.push('aac '+(await AudioEncoder.isConfigSupported({codec:'mp4a.40.2',sampleRate:48000,numberOfChannels:1,bitrate:96000})).supported)}catch(e){o.push('audio '+e)}return o.join(', ')})()"))

# mira com um dedo de verdade: no tutorial, Confirmar só liga depois de mirar
p.toca('Tutorial'); p.espera("!document.getElementById('ok').hidden&&document.getElementById('ok').disabled", 20); time.sleep(3)
tam = [int(x) for x in re.findall(r'(\d+)x(\d+)', adb('shell', 'wm', 'size'))[-1]][::-1]
antes, achou = p.js("document.getElementById('ok').disabled"), False
for fy in range(30, 92, 5):
    for fx in range(18, 74, 3):
        x, y = tam[0] * fx // 100, tam[1] * fy // 100
        adb('shell', 'input', 'swipe', str(x), str(y), str(x - 170), str(y), '200')
        if not p.js("document.getElementById('ok').disabled"):
            achou = True
            break
    if achou:
        break
time.sleep(.5); foto('1b-mira')
confere('mirar com o dedo', bool(antes and achou), f'antes desligado: {antes}, ponto {fx},{fy}')
p = abre(); time.sleep(3); p.js("window.ERROS=[];addEventListener('error',e=>ERROS.push(e.message));addEventListener('unhandledrejection',e=>ERROS.push(String(e.reason)));0")
print('quadro de vídeo:', p.js('''(async()=>{const o=[],T=()=>performance.now();for(const [w,h] of [[360,640],[1080,1920]])for(const willReadFrequently of [false,true]){
 const k=document.createElement('canvas');k.width=w;k.height=h;const x=k.getContext('2d',{willReadFrequently});let q=0,a=0,b=0,r=0;const e=new VideoEncoder({output:()=>q++,error:z=>o.push(String(z))});
 e.configure({codec:'vp09.00.40.08',width:w,height:h,bitrate:4e6,framerate:30});for(let i=0;i<3;i++){let t=T();x.fillStyle=['red','lime','blue'][i];x.fillRect(0,0,w,h);const f=new VideoFrame(k,{timestamp:i*33333});a+=T()-t;t=T();e.encode(f);f.close();while(q<=i&&T()-t<30000)await new Promise(z=>setTimeout(z,1));b+=T()-t;t=T();await new Promise(z=>{const c=new MessageChannel();c.port1.onmessage=z;c.port2.postMessage(0)});r+=T()-t}
 e.close();o.push(`${w} leitura ${willReadFrequently}: criar ${Math.round(a/3)} codificar ${Math.round(b/3)} respiro ${Math.round(r/3)} ms`)}return o.join(' | ')})()'''))

# partida
p.toca('Jogar offline'); time.sleep(.5); p.toca('Contra o computador'); time.sleep(1.5); foto('2-time')
p.js("(()=>{const t=document.getElementById('timed');if(t.checked)t.click()})()")
p.toca('Começar'); time.sleep(3); foto('3-partida')
adb('shell', 'input', 'keyevent', '4'); p.espera(ABERTO, 15); time.sleep(1)
confere('voltar abre as opções na partida', p.js(ABERTO) and 'pausada' in p.js(CARTAO)); foto('4-opcoes')
adb('shell', 'input', 'keyevent', '4'); p.espera('!(' + ABERTO + ')', 15)
confere('voltar fecha as opções', not p.js(ABERTO))

# joga até o fim
fim = time.time() + 420
while time.time() < fim and not p.js(ABERTO):
    p.js("(()=>{const b=document.getElementById('ok');if(!b.hidden&&!b.disabled)b.click()})()")
    time.sleep(.6)
confere('partida até o fim', 'Placar final' in p.js(CARTAO), p.js(CARTAO).replace('\n', ' '))
foto('6-fim')
p.toca('Ver replays'); time.sleep(1.5); foto('7-replays')
p.js("document.getElementById('mn').click();[...document.querySelectorAll('[data-m]')].slice(0,2).forEach(b=>b.click())")
p.js(VIDEO_CURTO); t = time.time(); p.toca('Baixar vídeo')
p.espera("/Vídeo pronto|não saiu/.test(" + CARTAO + ")", 900)
confere('montar o vídeo', 'Vídeo pronto' in p.js(CARTAO), f'{time.time() - t:.0f} s, {p.js("window.TEMPO")} ' + p.js(CARTAO).replace('\n', ' '))
p.toca('Baixar'); p.espera("/Salvo|Não deu/.test(document.getElementById('salvo')?.textContent||'')", 60)
confere('salvar na galeria', 'Salvo' in p.js("document.getElementById('salvo')?.textContent||''")); foto('8-video')
q = adb('shell', 'content', 'query', '--uri', 'content://media/external/video/media', '--projection', '_display_name:relative_path:_size:is_pending')
confere('vídeo aparece na galeria', 'Bugigol' in q and 'bugigol' in q, q)
v = adb('shell', 'ls', '/sdcard/Movies/Bugigol/').split('\n')[0]
adb('pull', f'/sdcard/Movies/Bugigol/{v}', 'fotos/video.mp4')
p.toca('Compartilhar'); time.sleep(4)
confere('janela de compartilhar', bool(re.search('Chooser|Resolver', adb('shell', 'dumpsys', 'activity', 'activities')))); foto('9-compartilhar')
na_frente = lambda: PKG + '/' in (re.findall(r'mCurrentFocus=.*', adb('shell', 'dumpsys', 'window')) or [''])[-1]
for n in range(5): # fecha a janela de compartilhar
    if na_frente():
        break
    adb('shell', 'input', 'keyevent', '4'); time.sleep(3)
print('janela de compartilhar fechada depois de', n, 'toques; tela:', p.js("document.querySelector('#card h2').textContent"))
adb('shell', 'input', 'keyevent', '4'); p.espera("/Replays da partida/.test(" + CARTAO + ")", 15)
confere('voltar sai do vídeo para os replays', 'Replays da partida' in p.js(CARTAO))
confere('sem erros no jogo', not p.js('ERROS.length'), str(p.js('ERROS.join(" | ")')))

# online de verdade: cria uma sala e apaga
p = abre(); p.toca('Jogar online'); time.sleep(.5); p.toca('Criar sala')
confere('criar sala online', p.espera("!!document.querySelector('#card .code')", 40), p.js(CARTAO).replace('\n', ' ')[:160]); foto('10-sala')
p.toca('Mandar convite'); time.sleep(3); foto('11-convite'); adb('shell', 'input', 'keyevent', '4'); time.sleep(1); p.toca('Cancelar'); time.sleep(2)

# mesma rede Wi-Fi, com sockets de verdade: o computador faz o papel do outro celular
import socket
ALFABETO = 'ABCDEFGHJKLMNPQRSTUVWXYZ'


def codigo(ip):
    c, d = [int(x) for x in ip.split('.')[2:]]
    x, t = ((c * 256 + d) * 77711 + 90001) % 24 ** 4, ''
    for _ in range(4):
        t, x = ALFABETO[x % 24] + t, x // 24
    return t


class Outro:
    def __init__(self, s): s.settimeout(20); self.s, self.f = s, s.makefile('r', encoding='utf-8')
    def fala(self, **o): self.s.sendall((json.dumps(o) + '\n').encode())
    def ate(self, cond):
        while True:
            q = json.loads(self.f.readline())
            if q.get('pulso'):
                self.fala(pulso=1)
            elif cond(q):
                return q


TIME = json.dumps({'team': ['sal', 'tpa', 'gel', 'man'], 'form': 'equ', 'skin': ''})
TIME60 = json.dumps({**json.loads(TIME), 'p': 1})  # p: conhece os 60 segundos de escolha
RODADA = "document.getElementById('round').textContent"
JOGA = "(()=>{const b=document.getElementById('ok');if(!b.hidden&&!b.disabled){b.click();return true}})()"
p = abre(); versao = p.js("document.querySelector('script[src*=\"regras.js\"]').src.split('v=')[1]")
print('endereços:', p.js("Capacitor.Plugins.Lan.enderecos().then(r=>r.l.join())"))
p.toca('Jogar em LAN'); time.sleep(2); foto('13-wifi'); p.toca('Criar sala')
confere('criar sala no Wi-Fi', p.espera("!!document.querySelector('#card .code')", 15), p.js(CARTAO).replace('\n', ' ')); foto('14-sala-wifi')
achou = p.js("Capacitor.Plugins.Lan.procurar({ms:1500}).then(r=>JSON.stringify(r.l))")
confere('sala aparece na busca', bool(re.search(r'[A-Z]{12} 0', achou)), achou)
adb('forward', 'tcp:47654', 'tcp:47653')
try:
    o = Outro(socket.create_connection(('localhost', 47654), 10))
    o.fala(op='entra', n=1, uid='COMPUTADOR', v=versao, time=TIME60, id='')
    r = o.ate(lambda q: q.get('n') == 1); sala = o.ate(lambda q: 's' in q)['s']
    confere('escolha antes do jogo', p.espera("!!document.getElementById('prazo')", 15)); time.sleep(1); foto('14b-escolha'); p.toca('Pronto')
    s0 = o.ate(lambda q: (q.get('s') or {}).get('pronto', {}).get('0_0', {}).get('0'))
    o.fala(op='joga', n=9, k='0_0', p={**json.loads(TIME), 'skin': 'qua1'}, m='p')
    confere('outro aparelho entra na sala', r.get('ok') == 1 and p.espera(RODADA + ".startsWith('Rodada 1')", 15), str(r)); time.sleep(1); foto('15-partida-wifi')
    p.espera(JOGA, 15); s0 = o.ate(lambda q: (q.get('s') or {}).get('pronto', {}).get('0_1', {}).get('0'))
    escondida = '0' not in s0['j'].get('0_1', {})
    o.fala(op='joga', n=2, k='0_1', p={'a': [None] * 4, 'u': None}, m=s0['s']['pronto']['0_1']['0'])
    r = o.ate(lambda q: q.get('n') == 2)
    confere('rodada pelo Wi-Fi', r.get('ok') == 1 and p.espera(RODADA + ".startsWith('Rodada 2')", 40), str(r))
    confere('jogada fica escondida até os dois confirmarem', escondida)
    o.fala(op='sai', n=3)
    confere('avisa quando o outro sai', p.espera("/saiu/.test(" + CARTAO + ")", 15))
except Exception as e:
    confere('partida como dono da sala', False, repr(e))

# agora o app é quem entra
srv = socket.create_server(('0.0.0.0', 47653)); srv.settimeout(25)
p = abre(); p.toca('Jogar em LAN'); time.sleep(1); p.toca('Entrar com código'); time.sleep(1); p.js("document.getElementById('cod').value='" + codigo('10.0.2.2') + "'"); p.toca('Continuar')
try:
    o = Outro(srv.accept()[0]); q = o.ate(lambda q: q.get('op') == 'entra')
    o.fala(n=q['n'], ok=1, id='ABCDEFGHJKLM')
    o.fala(s={'v': 1, 'id': 'ABCDEFGHJKLM', 'u0': 'X', 'u1': q['uid'], 'semente': 123, 'tempo': False, 'time': {'0': TIME, '1': q['time']}, 'on': {'0': True, '1': True}}, j={})
    ok = p.espera(RODADA + ".startsWith('Rodada 1')", 15); time.sleep(1); foto('16-convidado'); p.espera(JOGA, 15)
    q = o.ate(lambda q: q.get('op') == 'joga')
    confere('entrar pelo código', ok and q['k'] == '0_1', str(q)[:120]); o.fala(n=q['n'], ok=1); o.fala(s=None)
except Exception as e:
    confere('entrar pelo código', False, repr(e) + ' ' + p.js(CARTAO).replace('\n', ' '))
srv.close()

# teclado aberto: o campo do código e o botão continuam à vista
p = abre(); p.toca('Jogar online'); time.sleep(1); p.toca('Entrar com código'); time.sleep(1); adb('shell', 'input', 'tap', str(tela[1] // 2), str(tela[0] // 2)); time.sleep(4)
print('altura com teclado:', p.js('innerHeight'), p.js("(()=>{const a=document.getElementById('cod').getBoundingClientRect(),b=document.getElementById('c0').getBoundingClientRect();return [a.top,a.bottom,b.top,b.bottom].map(Math.round).join()})()")); foto('11b-teclado')

# campeonato: fechar o app no meio da partida não apaga o placar
p = abre(); p.toca('Jogar offline'); time.sleep(.5); p.toca('Campeonato'); time.sleep(1); p.toca('Começar'); time.sleep(1); foto('11c-tabela'); p.toca('Continuar'); time.sleep(1); p.toca('Jogar'); time.sleep(3); foto('11d-campeonato')
p = abre(); p.toca('Jogar offline'); time.sleep(.5); p.toca('Campeonato'); time.sleep(1)
confere('partida do campeonato guardada', p.toca('Voltar ao jogo'))

# sem internet
adb('shell', 'cmd', 'connectivity', 'airplane-mode', 'enable'); time.sleep(3)
p = abre(); time.sleep(3)
confere('abre sem internet', p.js(LETRAS) and p.toca('Jogar offline') and p.toca('Campeonato')); time.sleep(1.5); foto('12-sem-internet')
adb('shell', 'cmd', 'connectivity', 'airplane-mode', 'disable')
open('fotos/registro.txt', 'w').write(adb('logcat', '-d', '-v', 'brief', '*:W')[-60000:])
print('FALHAS:', falhas or 'nenhuma')
sys.exit(1 if falhas else 0)
