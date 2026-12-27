# Peteleco FC

Futebol de mesa por turnos simultâneos, com objetos da cozinha. Cada time puxa seus bonecos para trás, como na sinuca, em segredo, e tudo se move junto.

O nome é provisório.

## Pastas

- `public/index.html`: telas, desenho em 3D e controles.
- `public/regras.js`: física, bonecos, poderes e computador, sem nada de tela.
- `public/online.js`: salas por código e troca de jogadas pelo Firebase.
- `database.rules.json`: regras de segurança do banco. Mudou aqui, publique também no console do Firebase.
- `testes/equilibrio.js`: simula partidas para conferir se nada está forte demais.
- `testes/seguranca.js`: tenta burlar as regras do banco.
- `testes/banco_simulado.js` e `testes/online_bots.py`: partidas online completas num banco de mentira.

## Como jogar no computador

Abra `public/index.html` no navegador.

## Etapas

- [x] 1. Protótipo
- [x] 2. Bonecos, poderes, formações e computador em três níveis
- [ ] 3. Online por código, com Firebase
- [ ] 4. Visual, sons e tutorial
- [ ] 5. App Android e partida LAN
- [ ] 6. Lançamento
