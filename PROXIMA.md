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
- Aviso de gol (`#gol`, em tela baixa): aparece em cima do contador de rodadas e o esconde (print do dono, celular deitado, 29/12/2026). Descer para logo abaixo do contador, entre os dois técnicos, sem tapar os técnicos nem o campo. Testar com o nome mais comprido e em 891x412, 740x360 e 640x360.
- Tela de time: arrastar as listas de Time, Campo e Bola com o dedo não funciona direito no celular (print do dono, 29/12/2026). Ele quer trocar por um menu seletor e vai mandar um desenho. ESPERAR o desenho antes de fazer. No mesmo print, "Nível do computador" fica escondido atrás dos botões.
- (outros bugs e pedidos que o dono mandar)

## Ideias, esperando decisão do dono
- Campeonato de pontos corridos com os 16 times (15 rodadas, 8 classificados).
- Torneio com amigos no mesmo Wi-Fi.
- Novos desafios da Coleção, pela planilha "Bugigol".
- Botão de opinião, reações rápidas, desafio do dia, inglês e espanhol.
