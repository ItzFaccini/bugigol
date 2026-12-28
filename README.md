# Peteleco FC

Futebol de mesa por turnos simultâneos, com objetos da cozinha. Cada time puxa seus bonecos para trás, como na sinuca, em segredo, e tudo se move junto.

O nome é provisório.

## Pastas

- `docs/index.html`: telas, desenho em 3D e controles.
- `docs/regras.js`: física, bonecos, poderes e computador, sem nada de tela.
- `docs/comodos.js`: aparência dos oito cômodos da casa (bonecos, técnicos, bolas, campos e cenários).
- `docs/som.js`: sons feitos na hora, sem arquivos de áudio.
- `docs/video.js`: monta o vídeo dos gols para baixar (usa `docs/vendor/mp4-muxer.js`).
- `docs/online.js`: salas por código e troca de jogadas pelo Firebase.
- `database.rules.json`: regras de segurança do banco. Mudou aqui, publique também no console do Firebase.
- `testes/equilibrio.js`: simula partidas para conferir se nada está forte demais.
- `testes/seguranca.js`: tenta burlar as regras do banco.
- `testes/banco_simulado.js` e `testes/online_bots.py`: partidas online completas num banco de mentira.

## Como jogar no computador

No site: https://itzfaccini.github.io/peteleco-fc/

Sem internet, abra `docs/index.html` no navegador (só o online não funciona assim).

## Etapas

- [x] 1. Protótipo
- [x] 2. Bonecos, poderes, formações e computador em três níveis
- [x] 3. Online por código, com Firebase
- [x] 4. Visual, sons e tutorial
- [x] Extra: campeonato da casa, em pontos corridos e mata-mata, com 8 cômodos
- [ ] 5. App Android e partida LAN
- [ ] 6. Lançamento
