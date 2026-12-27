# Notas para o Claude

- Responda em português do Brasil. O dono do projeto não programa: explique sem jargão.
- `public/regras.js` não pode usar nada de tela. Dentro de `step`, use só `+ - * /` e `Math.sqrt`: os dois aparelhos precisam chegar ao mesmo resultado na partida online. Nada de `Math.random`, `sin`, `cos` ou relógio ali.
- A ordem das trombadas alterna entre os times a cada passo. Sem isso, um time ganha mais que o outro.
- Mudou boneco, poder ou formação? Rode `node testes/equilibrio.js 400`. A meta é ficar perto de 50%; com 400 partidas, uns 5 pontos de diferença podem ser só sorte.
- A câmera é uma só: 3D vista de lado. Em celular em pé, a partida é girada por CSS (classe `rot`), então toque e tamanhos usam `at`, `VW` e `VH`, nunca `clientX` e `innerWidth` direto.
- A mira é de puxar para trás, com no máximo 70 px, e encolhe perto da borda da tela.
- Nada de nomes, arte ou textos do Bobble League.
