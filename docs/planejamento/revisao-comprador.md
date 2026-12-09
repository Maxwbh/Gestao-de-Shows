# Revisão · Jornada do comprador

Revisão de 04/12/2026 das [HUs](historias/README.md) e do [fluxo de telas](fluxo-de-telas.md) do ponto de vista de quem compra, no caso Expressar: comprar o kit, usar os cupons para comprar ingressos, ver os ingressos e abrir o comprovante na entrada.

## Jornada

| Passo | O que o comprador faz | HUs | Tela |
|---|---|---|---|
| 1 · Comprar o kit | Abre a página do evento, escolhe o kit, entra na conta, vê o resumo (cupons, quando valem, reembolso) e paga sem taxa | [HU-042](historias/EP05-vitrine-e-descoberta/HU-042-pagina-do-evento.md), 168, 163, 001, 002, 053, 054 | B01, K04 |
| 2 · Receber os cupons | Recebe o e-mail e vê os 2 cupons em "Meus kits" (100% com 5 usos e 20% com 10 usos); usa ou passa o código | [HU-164](historias/EP14-kits-de-ingressos-e-cupons-de-kit/HU-164-cupons-do-kit.md) | K05 |
| 3 · Comprar ingresso com cupom | Quando a venda de ingressos abre, toca "Usar agora" ou abre o link; escolhe a sessão e 1 Inteira; o cupom já vem preenchido | [HU-165](historias/EP14-kits-de-ingressos-e-cupons-de-kit/HU-165-aplicar-cupons-de-kit-na-compra.md), 162, 181 | K06, K07 |
| 4 · Ver os ingressos | Em "Meus ingressos", vê cada ingresso com sessão, participante e situação | [HU-060](historias/EP07-area-do-participante/HU-060-meus-ingressos.md), 122 | B08 |
| 5 · Entrar no evento | Toca "Abrir ingresso" e mostra o QR Code na portaria | [HU-056](historias/EP06-carrinho-checkout-e-pagamento/HU-056-confirmacao-do-pedido-e-envio-do-ingresso.md), 070, 071 | B09 |

## Corrigido nas HUs

| HU | Problema | Correção |
|---|---|---|
| [HU-042](historias/EP05-vitrine-e-descoberta/HU-042-pagina-do-evento.md) | Página do evento sem estado das vendas, kits nem sessões | Mostra o estado de cada venda, "Kits e pacotes" e as sessões com disponibilidade; link com cupom antes da abertura diz quando abre |
| [HU-168](historias/EP14-kits-de-ingressos-e-cupons-de-kit/HU-168-kits-na-pagina-do-evento.md) | Comprar kit sem login nem resumo antes de pagar | Leva ao login e volta ao kit; resumo com cupons, quando valem, preço sem taxa e regra de reembolso |
| [HU-163](historias/EP14-kits-de-ingressos-e-cupons-de-kit/HU-163-vender-ou-emitir-o-kit.md) | Dizia "emissão manual fora do escopo", contra a decisão de 04/12 | Kit sem cobrança para a conta do comprador ([HU-035](historias/EP04-ingressos/HU-035-cortesias.md)); reserva do kit com o tempo do carrinho; confirmação leva a "Meus kits" |
| [HU-164](historias/EP14-kits-de-ingressos-e-cupons-de-kit/HU-164-cupons-do-kit.md) | Não dizia que o titular pode usar os próprios cupons, nem que quem recebe precisa de conta | Botão "Usar agora"; quem recebe usa com a própria conta |
| [HU-165](historias/EP14-kits-de-ingressos-e-cupons-de-kit/HU-165-aplicar-cupons-de-kit-na-compra.md) | "O titular escolhe a sessão", mas quem compra pode ser outra pessoa; link do cupom sem login não descrito | Quem compra escolhe a sessão; link sem login passa pelo login e volta com o cupom |
| [HU-060](historias/EP07-area-do-participante/HU-060-meus-ingressos.md) | Sem critérios de aceite | Abas Meus ingressos e Meus kits; situação de cada ingresso; "Abrir ingresso", PDF e cancelamento |
| [HU-056](historias/EP06-carrinho-checkout-e-pagamento/HU-056-confirmacao-do-pedido-e-envio-do-ingresso.md) | Sem descrição da tela de entrada | "Ingresso para entrada": tela para o celular com QR grande, participante, sessão, portões, tipo, código curto e situação em texto; ingresso cancelado sem QR |

## Matriz de UX do comprador (04/12/2026)

Princípio: **comprar o kit libera cupons; o ingresso com QR Code só existe depois que a compra para uma sessão é confirmada.**

| Etapa | O que o comprador espera | Aplicado nas HUs |
|---|---|---|
| 0 · Entrar no site | Ver a lista de eventos | [HU-040](historias/EP05-vitrine-e-descoberta/HU-040-pagina-inicial-vitrine.md): vitrine com o estado das vendas; logado, Eventos · Meus kits · Meus ingressos; perfil e Sair no menu da conta |
| 1 · Comprar o kit | "Quero saber o que recebo, quanto custa e quando posso usar." | [HU-168](historias/EP14-kits-de-ingressos-e-cupons-de-kit/HU-168-kits-na-pagina-do-evento.md): preço, cupons por desconto, janela de uso, "o kit não reserva lugar". [HU-163](historias/EP14-kits-de-ingressos-e-cupons-de-kit/HU-163-vender-ou-emitir-o-kit.md): Aguardando pagamento e "Ver meus cupons" |
| 2 · Encontrar e usar um cupom | "Quero saber qual código ainda posso usar e ir direto à compra." | [HU-164](historias/EP14-kits-de-ingressos-e-cupons-de-kit/HU-164-cupons-do-kit.md): cupons disponíveis em destaque e "Usar cupom"; venda fechada mostra a abertura. [HU-165](historias/EP14-kits-de-ingressos-e-cupons-de-kit/HU-165-aplicar-cupons-de-kit-na-compra.md): login preserva o código |
| 3 · Escolher a sessão e confirmar | "Quero escolher sábado ou domingo e conferir quanto vou pagar." | [HU-165](historias/EP14-kits-de-ingressos-e-cupons-de-kit/HU-165-aplicar-cupons-de-kit-na-compra.md): disponibilidade por sessão, resumo, R$ 0,00 com "Confirmar ingresso" sem pagamento, sessão esgotada sugere a outra, sem cupom a definir: a venda de ingressos só abre com os descontos definidos |
| 4 · Ver os ingressos | "Quero saber se meu ingresso já está pronto e para qual sessão." | [HU-060](historias/EP07-area-do-participante/HU-060-meus-ingressos.md): próximos primeiro; Aguardando pagamento, Emitindo ingresso, Disponível; PDF mesmo com falha do e-mail |
| 5 · Abrir o ingresso na entrada | "Quero mostrar o QR Code rapidamente no celular." | [HU-056](historias/EP06-carrinho-checkout-e-pagamento/HU-056-confirmacao-do-pedido-e-envio-do-ingresso.md): Ingresso para entrada com QR em destaque, "1 de 3" e "Baixar PDF" antes do dia; dados salvos no aparelho para abrir sem internet |

**Termos da interface:** "Ingresso para entrada" é a tela com o QR Code; "Comprovante de pagamento" é o registro financeiro do pedido.

## Teste da jornada no celular

1. Comprar o Kit Expressar, usar um cupom de 100% para domingo, localizar o ingresso de domingo em Meus ingressos e abrir o QR Code. Repetir em modo avião: o ingresso abre com "Salvo neste aparelho".
2. Repetir com pagamento pendente (Pix aguardando) e com falha no envio do e-mail.
3. Abrir o link do cupom antes da abertura das vendas, sem estar logado e com o sábado esgotado ([HU-165](historias/EP14-kits-de-ingressos-e-cupons-de-kit/HU-165-aplicar-cupons-de-kit-na-compra.md)).
4. Ler o QR na portaria (P01) para fechar o percurso. A homologação funcional fica para a implementação.

## Decidido (04/12/2026)

1. **Vários usos de cupom de kit:** os dois jeitos valem: um pedido com vários ingressos Inteira, cada um com um uso de cupom (o mesmo código ou códigos diferentes), ou compras separadas. Cupom de kit não se mistura com cupom promocional ([HU-164](historias/EP14-kits-de-ingressos-e-cupons-de-kit/HU-164-cupons-do-kit.md), [HU-165](historias/EP14-kits-de-ingressos-e-cupons-de-kit/HU-165-aplicar-cupons-de-kit-na-compra.md)).
2. **Participantes:** para cada ingresso, nome e e-mail; o CPF fica vinculado ao do comprador ([HU-051](historias/EP06-carrinho-checkout-e-pagamento/HU-051-dados-dos-participantes.md)).
3. **Vários kits:** o comprador pode comprar mais de um kit no mesmo pedido ([HU-168](historias/EP14-kits-de-ingressos-e-cupons-de-kit/HU-168-kits-na-pagina-do-evento.md)).
4. **Preço de referência:** o desconto percentual incide sobre o preço do ingresso no momento da compra ([HU-161](historias/EP14-kits-de-ingressos-e-cupons-de-kit/HU-161-regras-de-desconto-e-validade-por-item.md), [HU-165](historias/EP14-kits-de-ingressos-e-cupons-de-kit/HU-165-aplicar-cupons-de-kit-na-compra.md)).
5. **Cupom vazado:** o comprador não cancela cupom; fala com a organização. O administrador busca o código e clica em **Regerar** com o motivo: o antigo fica Finalizado e um novo com os usos restantes vai para o titular ([HU-183](historias/EP14-kits-de-ingressos-e-cupons-de-kit/HU-183-regerar-cupom-de-kit-vazado.md)).
6. **Desconto a definir:** enquanto algum kit do evento tiver desconto a definir, a venda de ingressos não abre; o administrador define o desconto (K03) para liberar. Na compra nunca aparece cupom a definir ([HU-162](historias/EP14-kits-de-ingressos-e-cupons-de-kit/HU-162-desconto-a-definir.md), [HU-181](historias/EP14-kits-de-ingressos-e-cupons-de-kit/HU-181-abrir-e-fechar-a-venda-de-kits.md)).
7. **Ingresso sem internet:** a tela "Ingresso para entrada" grava os dados no aparelho e abre offline na portaria; só os ingressos ficam salvos, não o comprovante nem os pedidos pendentes ([HU-056](historias/EP06-carrinho-checkout-e-pagamento/HU-056-confirmacao-do-pedido-e-envio-do-ingresso.md)).
8. **Prazo do desconto a definir:** sempre a abertura da venda de ingressos; com ela aberta, não se cria kit "a definir"; definido depois da data agendada, a confirmação oferece "Abrir a venda de ingressos agora" ([HU-162](historias/EP14-kits-de-ingressos-e-cupons-de-kit/HU-162-desconto-a-definir.md)).

9. **Compra em 3 etapas:** Ingressos → Participantes → Pagamento na mesma tela Compra, com total visível e Voltar; cupom opcional por ingresso; pedido de R$ 0,00 termina em "Confirmar ingresso" ([HU-165](historias/EP14-kits-de-ingressos-e-cupons-de-kit/HU-165-aplicar-cupons-de-kit-na-compra.md)).
10. **Carrinho do visitante:** sem login, o visitante adiciona ingressos ao carrinho; aplicar cupom ou continuar exige login. O carrinho fica gravado e não reserva lugar até o comprador logado continuar ([HU-001](historias/EP01-contas-e-permissoes/HU-001-cadastro-de-comprador.md), [HU-050](historias/EP06-carrinho-checkout-e-pagamento/HU-050-reserva-temporaria-no-carrinho.md)).

11. **Cupons do kit com usos:** um cupom por item do kit, com usos (Kit Expressar: 100% × 5 e 20% × 10); usos em várias compras, só na Inteira; qualquer pessoa com o código usa com a própria conta; outro comprador recebe outros códigos ([HU-164](historias/EP14-kits-de-ingressos-e-cupons-de-kit/HU-164-cupons-do-kit.md), [HU-165](historias/EP14-kits-de-ingressos-e-cupons-de-kit/HU-165-aplicar-cupons-de-kit-na-compra.md)).

12. **Último uso disputado:** só o primeiro pedido leva; o outro vê a mensagem, o ingresso fica no carrinho sem o cupom e nada é cobrado ([HU-164](historias/EP14-kits-de-ingressos-e-cupons-de-kit/HU-164-cupons-do-kit.md)).

## Revisão de 09/12/2026

Depois das decisões de 09/12 (sem boleto, sem perguntas e sem busca no MVP; 15 min para pagar; política no MVP; transferência; criança até 2 anos), a jornada foi revista de novo.

**Corrigido nas HUs**

| HU | Problema | Correção |
|---|---|---|
| [HU-040](historias/EP05-vitrine-e-descoberta/HU-040-pagina-inicial-vitrine.md) | Falava em eventos "por categoria" | Lista dos publicados, próximos primeiro; busca e categorias na Release 2 |
| [HU-042](historias/EP05-vitrine-e-descoberta/HU-042-pagina-do-evento.md) | Página do evento sem a política nem a regra da criança | Mostra a política ([HU-019](historias/EP02-gestao-de-eventos/HU-019-politica-do-evento.md)) e "Crianças até 2 anos não pagam" |
| [HU-051](historias/EP06-carrinho-checkout-e-pagamento/HU-051-dados-dos-participantes.md) | Ainda pedia respostas às perguntas do evento | Perguntas na Release 2 |
| [HU-056](historias/EP06-carrinho-checkout-e-pagamento/HU-056-confirmacao-do-pedido-e-envio-do-ingresso.md) | Ingresso transferido continuava salvo no aparelho de quem transferiu | Passa a "Transferido", sem QR; offline, o QR antigo é recusado |
| [HU-060](historias/EP07-area-do-participante/HU-060-meus-ingressos.md) | Sem as situações Transferido, Recebido e Pagamento expirado | Incluídas |
| [HU-061](historias/EP07-area-do-participante/HU-061-editar-dados-do-participante.md) | Editava o CPF do participante, que não existe por ingresso | Corrige nome e e-mail |
| [HU-062](historias/EP07-area-do-participante/HU-062-transferir-ingresso.md) | "Como participante", mas quem tem "Meus ingressos" é o comprador | "Como comprador" |
| [HU-063](historias/EP07-area-do-participante/HU-063-solicitar-cancelamento-reembolso.md) | Não dizia o que acontece com o uso do cupom ao cancelar | Uso volta se a venda de ingressos ainda estiver aberta ([HU-082](historias/EP09-financeiro-e-recebimentos/HU-082-gestao-de-reembolsos.md)) |
| [HU-066](historias/EP07-area-do-participante/HU-066-exportar-excluir-meus-dados.md) | Sem critérios de aceite | Baixar dados, excluir conta (depois do evento, se houver ingresso válido), anonimização |
| [HU-163](historias/EP14-kits-de-ingressos-e-cupons-de-kit/HU-163-vender-ou-emitir-o-kit.md) | Kit pago por boleto e reserva que cancelava o Pix em 5 min | Pix ou cartão; 15 min para pagar |
| [HU-164](historias/EP14-kits-de-ingressos-e-cupons-de-kit/HU-164-cupons-do-kit.md) | Pedido de kit aguardando pagamento sem lugar na tela | Topo de "Meus kits", com "Pagar agora" |
| [HU-165](historias/EP14-kits-de-ingressos-e-cupons-de-kit/HU-165-aplicar-cupons-de-kit-na-compra.md) | Cupom "Usado" e "volta a Disponível" (regra antiga, antes dos usos) | "Esgotado (1 de 1 uso)"; o pedido expirado devolve os usos; criança na etapa Ingressos e aceite da política no Pagamento |
| [HU-168](historias/EP14-kits-de-ingressos-e-cupons-de-kit/HU-168-kits-na-pagina-do-evento.md) | Compra do kit sem aceite das regras | Aceite: usos expiram no fim das vendas e reembolso só sem uso |

**Decidido depois (usuário, 09/12/2026):** "não permitir transferência na V1; deixar para a V3". A [HU-062](historias/EP07-area-do-participante/HU-062-transferir-ingresso.md) vai para a Release 3; os itens 1 e 2 abaixo ficam para quando ela for detalhada.

**Para decidir (09/12/2026)**

1. **Reembolso de ingresso transferido.** A [HU-062](historias/EP07-area-do-participante/HU-062-transferir-ingresso.md) diz que quem pede reembolso continua sendo o comprador. Se ele pedir depois de transferir, quem recebeu perde o ingresso. Proposta: ingresso transferido não pode ser reembolsado pelo comprador.
2. **[HU-061](historias/EP07-area-do-participante/HU-061-editar-dados-do-participante.md) × [HU-062](historias/EP07-area-do-participante/HU-062-transferir-ingresso.md).** Corrigir nome e e-mail do participante ([HU-061](historias/EP07-area-do-participante/HU-061-editar-dados-do-participante.md)) e transferir ([HU-062](historias/EP07-area-do-participante/HU-062-transferir-ingresso.md)) fazem quase a mesma coisa. Proposta: juntar na [HU-062](historias/EP07-area-do-participante/HU-062-transferir-ingresso.md), com "Corrigir dados" (mesma pessoa, sem novo QR) e "Transferir" (outra pessoa, novo QR).
3. **Reembolso do kit e o CDC.** O kit é vendido pela internet; o art. 49 do CDC dá 7 dias de arrependimento. Hoje o kit só é reembolsado sem nenhum uso. Validar com o jurídico se, dentro dos 7 dias, um kit com uso pode ser devolvido descontando os ingressos já emitidos.

## Para decidir (04/12/2026)

Nenhum ponto da jornada do comprador em aberto.

## Protótipo

- **Feito:** B01 Eventos (com o menu do comprador), K04 a K07 (kit, Meus kits, compra com vários cupons e R$ 0,00 sem pagamento), B08 Meus ingressos (Aguardando pagamento, Emitindo ingresso, Disponível, Comprovante de pagamento) e B09 Ingresso para entrada (1 de 3, Meia, Usado, Cancelado). Quadros `KitsComprador.dc.html` e `Comprador.dc.html`.
- **Só wireframe:** login e criação de conta ([HU-001](historias/EP01-contas-e-permissoes/HU-001-cadastro-de-comprador.md), [HU-002](historias/EP01-contas-e-permissoes/HU-002-login-e-recuperacao-de-senha.md)) e página do evento completa ([HU-042](historias/EP05-vitrine-e-descoberta/HU-042-pagina-do-evento.md)).
