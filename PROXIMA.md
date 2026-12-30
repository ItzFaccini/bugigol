# Próxima atualização (só publicar quando o dono disser)

## Já no site, falta no app
- Descrição própria de cada um dos 32 bonecos, sem comparar com a cozinha.
- Categorias: Pesado, Rápido, Refletor e Cúbico.

## Pronto aqui, falta terminar o teste e publicar
- Salão: botão Voltar sempre no alto, à esquerda; o voltar do Android também funciona com uma mesa escolhida. Falta rodar `testes/salao_bots.py` até o fim.

## A fazer
- Salão, mesa reservada: hoje qualquer pessoa pode tocar em "Sou o amigo" e tomar o lugar. Pedido do dono: código para o amigo e convite por link, para garantir os 3 minutos.
  - Ao reservar: mostrar um código curto e o botão "Convidar" (compartilhar o link; copiar, se não der).
  - O link leva o amigo direto para a mesa. Quem tocar na mesa roxa sem o link precisa digitar o código.
  - Conferir o código também nas regras do banco, não só na tela (hoje o código da sala fica visível em `mesas/`). Mudar regra do banco exige o ok do dono; depois, rodar `testes/seguranca.js` e `testes/salao_bots.py`.
  - Link abrindo no app, para quem tem: exige `assetlinks.json` no site e ajuste no manifesto. Sem o app, abre no navegador.
  - Quando os 3 minutos acabarem, a mesa abre para todos, como hoje.
  - Decidido pelo dono em 29/12/2026: segue este desenho, e a reserva continua em 3 minutos, para o jogo começar logo.
  - Aproveitar o mesmo link na "Criar sala" (sugestão minha; ele não se opôs).
- Aviso de gol (`#gol`, em tela baixa): aparece em cima do contador de rodadas e o esconde (print do dono, celular deitado, 29/12/2026). Descer para logo abaixo do contador, entre os dois técnicos, sem tapar os técnicos nem o campo. Texto novo, do dono (30/12/2026): "Mostarda marcou! 0 a 1", sem "do" nem "da", para todos os times. Testar com o nome mais comprido e em 891x412, 740x360 e 640x360.
- Tela de time: trocar as listas de arrastar (Time, Campo e Bola) por um seletor de setas, desenho do dono (29/12/2026): seta para a esquerda, retrato grande no meio, seta para a direita e o nome embaixo, com o cômodo entre parênteses: "Rolinho (Banheiro)". Igual para bola e campo. Motivo: arrastar com o dedo não funciona direito no celular.
  - Dá a volta no fim da lista (depois do último vem o primeiro). Setas grandes, de pelo menos 48 px. Segurar a seta passa rápido.
  - Ao trocar o time, o campinho e os nomes dos bonecos mudam na hora, como já é.
  - Vale também no online (salão, sala com código, Wi-Fi e os 60 segundos), com "Sorteado" como primeira opção.
  - Item ainda não ganho: cadeado no retrato e o desafio embaixo (quando `LIVRE` for false).
  - Com isso `barrinhas` e `.roupa` deixam de ser usadas nessa tela. "Nível do computador" precisa voltar a aparecer sem ficar atrás dos botões.
- Nome do jogador embaixo do placar de cada time (print do dono, 29/12/2026: logo abaixo de "Ketchup" à esquerda e de "Mostarda" à direita). DECIDIDO pelo dono:
  - App: nome do perfil do Google Play Games (não é o nome real da conta Google).
  - Site: apelido pronto, objeto + adjetivo ("Pipoca Veloz"), sem texto livre.
  - Sugestões minhas, a confirmar: quem está no app sem perfil do Play Games, ou não quis entrar, usa o apelido do site; contra o computador, "Computador" (perguntei duas vezes; ele não respondeu).
  - Na engrenagem, esconder o próprio nome e o do adversário: aprovado pelo dono (30/12/2026).
  - Exige: configurar os serviços do Play Games na Play Console (com o ok do dono), atualizar `docs/privacidade.html` e o formulário de segurança dos dados ANTES de publicar, mudar as regras do banco (ok do dono) e a nota "Não mostra nomes" no CLAUDE.md. Limitar o tamanho do nome e nunca tratá-lo como HTML.
  - O dono quer isso na MESMA atualização dos consertos, não numa seguinte (29/12/2026).
  - Adjetivo concordando com o objeto (Pipoca Maluca, Pneu Maluco). Não pode cobrir os técnicos.
- Fim do campeonato, quando o jogador é campeão (pedido do dono, 30/12/2026): cena com o time dele comemorando em volta da taça, dois bonecos de cada lado e o técnico atrás da taça.
  - Usar os 4 bonecos que ele escalou na final, cada um com a comemoração própria (`FESTA`), e a do técnico (`TEC`).
  - Pintar de trás para a frente: técnico, taça, bonecos. A taça não pode tapar o rosto do técnico.
  - Só para o jogador em 1º lugar, e sem pódio (decisão do dono, 30/12/2026).
  - Com papel picado nas cores do time e botão para baixar a cena em pé, para stories (ele aprovou: "muito bom").
- Campeonato: disputa de terceiro lugar entre os dois que perdem a semifinal (pedido do dono, 30/12/2026). Vale para 8 e 16 times.
  - Quem perde a semifinal joga essa partida em vez de ser eliminado ali. Se o jogador está na final, o computador resolve o 3º lugar.
  - Mata-mata: gol de ouro até alguém marcar. Mostrar no chaveamento, antes da final.
  - Mexe em `fase()` e no fim da copa: campeonatos já salvos precisam continuar abrindo. Rodar `testes/campeonato.py`.
  - Prêmio pelo 3º lugar: só se o dono definir (ele cuida das recompensas).
  - Jogador em 3º: animação do pódio com os técnicos do 1º, 2º e 3º, cada um com uma medalha do tipo roseta, aquela fita de premiação COLADA no peito, com as duas pontas penduradas (decisão do dono, 30/12/2026; antes seria no pescoço). Ouro, prata e bronze, com 1, 2 e 3 no centro. Um desenho só, pintado por cima do corpo (como `selo`), com a posição ajustada em cada um dos 16 técnicos, sem tapar rosto nem emblema.
  - Jogador em 2º: o mesmo pódio (decisão do dono, 30/12/2026). Pódio padrão: 1º no centro e mais alto, 2º um pouco mais baixo, 3º o mais baixo. Em 4º, ou eliminado antes, segue a tela de hoje.
- Tela inicial reorganizada (pedido do dono, 30/12/2026), de cima para baixo: "Jogar online"; "Jogar offline", que abre um menu com os modos sem internet (contra o computador, dois no mesmo aparelho, campeonato); "Jogar em LAN", que abre "Contra um amigo" e "Campeonato em LAN".
  - Manter Tutorial, Coleção e "Bonecos e poderes" à vista, e o título grande com a bola.
  - LAN só existe no app. Voltar do Android fecha o menu de dentro primeiro. Conferir `app/testes/celular.py`, que procura os botões pelo texto.
- Campeonato de pontos corridos com os 16 times: entra nesta atualização (decisão do dono, 30/12/2026). Todos contra todos, 15 rodadas, os 8 primeiros vão às quartas. Terceiro modo em `pickCup`. Sem prêmio próprio até ele definir.
- Campeonato em LAN com amigos (pedido do dono, 30/12/2026). DECIDIDO: fica para a atualização SEGUINTE; nesta, o botão aparece no menu como "Em breve".
  - Decidido por ele: quem sai é substituído pelo computador até voltar (nada de W.O.). Ele quer que outro celular assuma como organizador se o primeiro cair. Ele topa testar com uns 4 aparelhos.
  - Ideia técnica: todos guardam cópia da tabela e da partida; ordem de sucessão combinada na entrada; se o organizador some, o próximo da ordem abre a sala e os outros se ligam a ele. Se o antigo volta, entra como jogador comum. Cuidar de dois organizadores ao mesmo tempo (rede dividida).
  - Sugestões minhas, a confirmar: 3 a 8 amigos, computador completa até 4 ou 8, só mata-mata; quem volta reassume na rodada seguinte.
  - Limites: precisa todos no mesmo Wi-Fi; se a rede for o roteador do celular do organizador e ele for embora, a rede cai junto. `Fio.java` aceita 6 ligações (precisa de 7 para 8 jogadores) e `lan.js` trata um adversário só.
- Site: convite para baixar o app depois de alguns jogos (pedido do dono, 30/12/2026): "Está gostando? Baixe o app na Play Store".
  - Só no site, nunca dentro do app. Só LIGAR quando o app estiver público: em teste fechado o link da loja não funciona para quem não é testador. Deixar pronto e desligado.
  - Sugestões minhas, a confirmar: aparece no fim da 3ª partida terminada, nunca durante o jogo; "Agora não" some por mais 10 partidas, no máximo 3 vezes; quem tocou em baixar não vê mais. Só em Android; no computador, mostrar um QR code; no iPhone, não mostrar.
- Tela inicial, app e site: botãozinho do Instagram do jogo (pedido do dono, 30/12/2026), que abre https://www.instagram.com/jogabugigol/ (no app do Instagram, se houver; senão, no navegador).
  - Pequeno, num canto, sem disputar com os botões de jogar. Toque de pelo menos 48 px. No app, abrir fora do jogo (não dentro da tela do Capacitor). Sem código de rastreio do Instagram: é só um link.
- Tela inicial: botão de Configurações, a engrenagem (pedido do dono, 30/12/2026), para mexer em áudio e privacidade antes de jogar.
  - Mesmo painel da engrenagem da partida (`options`), sem "Sair". Vale o mesmo ajuste nos dois lugares, guardado no aparelho. O botão de som solto da tela inicial sai: o som passa a ficar aqui.
  - Áudio: controle de volume dos efeitos já nesta atualização (sugestão minha), com o mudo. Privacidade: esconder meu nome, esconder o nome do adversário e link da política de privacidade.
- (outros bugs e pedidos que o dono mandar)

## Ideias, esperando decisão do dono
- Novos desafios da Coleção, pela planilha "Bugigol".
- Música de fundo (ideia do dono, 30/12/2026, sem data). Primeira amostra, "Perseguição", feita em `musica/perseguicao.py` (52 s, emenda sozinha) e mandada a ele: esperando a opinião. Não entra no jogo sem ele aprovar. quando entrar, volume próprio, separado dos efeitos, em Configurações. Só música feita para o jogo ou com licença livre para uso comercial; cuidado com os vídeos dos gols nas redes.
- Botão de opinião, reações rápidas, desafio do dia, inglês e espanhol.
