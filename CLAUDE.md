# Notas para o Claude

- Responda em português do Brasil. O dono do projeto não programa: explique sem jargão.
- `docs/regras.js` não pode usar nada de tela. Dentro de `step`, use só `+ - * /` e `Math.sqrt`: os dois aparelhos precisam chegar ao mesmo resultado na partida online. Nada de `Math.random`, `sin`, `cos` ou relógio ali.
- A ordem das trombadas alterna entre os times a cada passo. Sem isso, um time ganha mais que o outro.
- Mudou boneco, poder ou formação? Rode `node testes/equilibrio.js 400`. A meta é ficar perto de 50%; com 400 partidas, uns 5 pontos de diferença podem ser só sorte.
- A câmera é uma só: 3D vista de lado. Em celular em pé, a partida é girada por CSS (classe `rot`), então toque e tamanhos usam `at`, `VW` e `VH`, nunca `clientX` e `innerWidth` direto.
- A mira é de puxar para trás, com no máximo 70 px, e encolhe perto da borda da tela.
- Nada de nomes, arte ou textos do Bobble League.
- Online: cada aparelho calcula a rodada sozinho. Toda jogada, inclusive a própria, passa por `fillPlan`, senão um arredondamento minúsculo faz os dois lados divergirem. `mark` detecta a divergência.
- Poder escolhido fica à mostra para o adversário na hora (`poder/` na sala) por pelo menos 4 segundos, e quem recebe ganha no mínimo 5 para reagir. Dá para voltar atrás só enquanto o outro não confirmou.
- `PACE` muda só o ritmo da animação. Mudou `regras.js` ou `online.js`? Aumente o `?v=` no `index.html`, para ninguém jogar com versão velha.
- Mudou `database.rules.json`? Rode `testes/seguranca.js`. Mudou o fluxo online? Rode os bots com pelo menos quatro partidas.
- `banco_simulado.js` precisa de `firebase-server` com `firebase@7`, instalados fora do projeto.
- Gol não abre painel: `cheer` roda a comemoração por `CHEER` segundos e o jogo segue sozinho. Painel só no fim da partida.
- Treino (`LESSON`, `lesson`): sempre dá para fazer gol. A mira do jogador é corrigida de leve e, depois de dois erros, a correção fica bem mais forte. Mexeu na física ou no campo? Teste as três jogadas com miras boas e ruins.
- A mesa não tem borda de madeira, a pedido do dono: a bola quica na linha azul.
- A cozinha é desenhada uma vez só, em `kitchen()`, e reaproveitada. Não desenhe nada pesado dela a cada quadro.
- Replay só no fim da partida (`goals`), a pedido do dono: durante o jogo não dava tempo. Cada gol é guardado por `keepGoal`, inclusive ao voltar para uma sala.
- Vídeo (`docs/video.js`, `scene`): refaz o gol num campo escondido trocando as variáveis de desenho por um instante (`on`). Criou variável nova que `draw`, `cheering` ou `salt` usam? Inclua na lista de `on`. O MP4 é montado no aparelho, sem servidor.
