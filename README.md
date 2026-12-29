# Bugigol

Futebol de mesa por turnos simultâneos, com objetos da cozinha. Cada time puxa seus bonecos para trás, como na sinuca, em segredo, e tudo se move junto.

## Pastas

- `docs/index.html`: telas, desenho em 3D e controles.
- `docs/regras.js`: física, bonecos, poderes e computador, sem nada de tela.
- `docs/comodos.js`: aparência dos oito cômodos da casa (bonecos, técnicos, bolas, campos e cenários).
- `docs/som.js`: sons feitos na hora, sem arquivos de áudio.
- `docs/video.js`: monta o vídeo dos gols para baixar (usa `docs/vendor/mp4-muxer.js`).
- `docs/online.js`: salas por código, mesas abertas com fila e troca de jogadas pelo Firebase.
- `docs/colecao.js`: desafios do campeonato e prêmios que eles liberam.
- `docs/lan.js`: partida pela mesma rede Wi-Fi, só no app; tem as mesmas funções de `online.js`.
- `docs/app.js`: ponte com o celular quando o jogo roda como app (galeria, compartilhar, botão voltar). No site não faz nada.
- `app/`: projeto Android (Capacitor), que empacota a pasta `docs/`.
- `database.rules.json`: regras de segurança do banco. Mudou aqui, publique também no console do Firebase.
- `testes/equilibrio.js`: simula partidas para conferir se nada está forte demais.
- `testes/seguranca.js`: tenta burlar as regras do banco.
- `testes/colecao.js`: confere os desafios e os prêmios.
- `testes/fila_bots.py`: mesas abertas com até 8 jogadores simulados, com quedas e abandonos.
- `testes/wifi_bots.py`: partidas pelo Wi-Fi numa rede de mentira, fechando o app no meio.
- `testes/banco_simulado.js` e `testes/online_bots.py`: partidas online completas num banco de mentira.

## Como jogar no computador

No site: https://jogabugigol.github.io/

Sem internet, abra `docs/index.html` no navegador (só o online não funciona assim).

## App Android

Cada envio ao ramo `app` faz o GitHub montar o instalador e testá-lo num celular virtual (`.github/workflows/app.yml`, `app/testes/celular.py`). O instalador e as fotos do teste ficam no ramo `apk-teste`.

O app de teste usa uma chave pública de propósito (`teste.keystore`). A chave da loja será outra e nunca entra no repositório.

## Etapas

- [x] 1. Protótipo
- [x] 2. Bonecos, poderes, formações e computador em três níveis
- [x] 3. Online por código, com Firebase
- [x] 4. Visual, sons e tutorial
- [x] Extra: campeonato da casa, em pontos corridos e mata-mata, com 8 cômodos
- [x] Extra: coleção com 21 prêmios
- [ ] Extra: mesas abertas com fila (prontas; falta ligar em `online.js`, depois das regras novas do banco)
- [ ] 5. App Android e partida LAN
- [ ] 6. Lançamento
