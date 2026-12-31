# Próxima atualização (só publicar quando o dono disser)

## Versão 34 (31/12/2026)
- Site publicado. Versão 34 e formulário de segurança dos dados aprovados pelo Google e publicados no teste fechado às 15:11, com o ok do dono.
- Play Games publicado, e a tela de permissão do Google (Google Cloud) em produção. Não ponha logotipo nela: exigiria verificação.

## A fazer
- Campeonato em LAN com amigos (pedido do dono, 30/12/2026).
  - Decidido por ele: quem sai é substituído pelo computador até voltar (nada de W.O.). Outro celular assume como organizador se o primeiro cair. Ele topa testar com uns 4 aparelhos.
  - Ideia técnica: todos guardam cópia da tabela e da partida; ordem de sucessão combinada na entrada; se o organizador some, o próximo da ordem abre a sala e os outros se ligam a ele. Se o antigo volta, entra como jogador comum. Cuidar de dois organizadores ao mesmo tempo (rede dividida).
  - Sugestões minhas, a confirmar: 3 a 8 amigos, computador completa até 4 ou 8, só mata-mata; quem volta reassume na rodada seguinte.
  - Limites: todos no mesmo Wi-Fi; se a rede for o roteador do celular do organizador e ele for embora, a rede cai junto. `Fio.java` aceita 6 ligações (precisa de 7 para 8 jogadores) e `lan.js` trata um adversário só.
- (outros bugs e pedidos que o dono mandar)

## No lançamento, com o ok do dono
- `LIVRE=false` em `docs/colecao.js`; `CONVITE=true` no `docs/index.html`; imagens novas na loja.

## Ideias, esperando decisão do dono
- Novos desafios da Coleção, pela planilha "Bugigol"; prêmio pelo 3º lugar.
- Pedir avaliação na loja depois de uma vitória.
- Botão de opinião, reações rápidas, desafio do dia.

## Confirmado pelo dono em 31/12/2026 para a próxima atualização
1. Traduções: inglês e espanhol. Todas as telas, nomes dos 32 bonecos e dos times, descrições, tutorial, avisos e política de privacidade. Abre no idioma do celular, com troca na engrenagem.
2. Campeonato em LAN com amigos (detalhes acima).
3. Diminuir o pacote da loja (5,8 MB em 31/12/2026) para menos de 3,8 MB, o limite do envio pelo navegador, para o Claude conseguir subir sozinho. Caminho: ligar a compactação do código Android (R8, `minifyEnabled`), com regras para o Capacitor, a `Casa` e o Play Games não quebrarem, e testar tudo de novo.

## Erros para corrigir na próxima atualização
- "O que mudou" com o celular no tema escuro: o texto de cada quadro fica branco em fundo quase branco (print do dono, 31/12/2026). `.mudou li` tem fundo claro fixo, mas herda a cor de letra do tema: dê cor fixa ao texto ou fundo escuro no tema escuro.
- Configurações no tema escuro: o link "Política de privacidade" quase não aparece (azul-escuro sobre azul-escuro).
- Ao testar qualquer tela nova, olhe também no tema escuro. Falta conferir assim: tabela, jogos da rodada, replays, salão e festa.
