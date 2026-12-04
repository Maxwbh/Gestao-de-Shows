# Revisão · Jornada do comprador

Revisão de 04/12/2026 das [HUs](historias-de-usuario.md) e do [fluxo de telas](fluxo-de-telas.md) do ponto de vista de quem compra, no caso Expressar: comprar o kit, usar os cupons para comprar ingressos, ver os ingressos e abrir o comprovante na entrada.

## Jornada

| Passo | O que o comprador faz | HUs | Tela |
|---|---|---|---|
| 1 · Comprar o kit | Abre a página do evento, escolhe o kit, entra na conta, vê o resumo (cupons, quando valem, reembolso) e paga sem taxa | HU-042, 168, 163, 001, 002, 053, 054 | K04 (protótipo), B02 (wireframe) |
| 2 · Receber os cupons | Recebe o e-mail e vê os 15 cupons em "Meus kits"; usa ou envia cada um | HU-164 | K05 |
| 3 · Comprar ingresso com cupom | Quando a venda de ingressos abre, toca "Usar agora" ou abre o link; escolhe a sessão e 1 Inteira; o cupom já vem preenchido | HU-165, 162, 181 | K06, K07 |
| 4 · Ver os ingressos | Em "Meus ingressos", vê cada ingresso com sessão, participante e situação | HU-060, 122 | só wireframe (B07) |
| 5 · Entrar no evento | Toca "Abrir ingresso" e mostra o QR Code na portaria | HU-056, 070, 071 | só wireframe (B07) |

## Corrigido nas HUs

| HU | Problema | Correção |
|---|---|---|
| HU-042 | Página do evento sem estado das vendas, kits nem sessões | Mostra o estado de cada venda, "Kits e pacotes" e as sessões com disponibilidade; link com cupom antes da abertura diz quando abre |
| HU-168 | Comprar kit sem login nem resumo antes de pagar | Leva ao login e volta ao kit; resumo com cupons, quando valem, preço sem taxa e regra de reembolso |
| HU-163 | Dizia "emissão manual fora do escopo", contra a decisão de 04/12 | Kit sem cobrança para a conta do comprador (HU-035); reserva do kit com o tempo do carrinho; confirmação leva a "Meus kits" |
| HU-164 | Não dizia que o titular pode usar os próprios cupons, nem que quem recebe precisa de conta | Botão "Usar agora"; quem recebe usa com a própria conta |
| HU-165 | "O titular escolhe a sessão", mas quem compra pode ser outra pessoa; link do cupom sem login não descrito | Quem compra escolhe a sessão; link sem login passa pelo login e volta com o cupom |
| HU-060 | Sem critérios de aceite | Abas Meus ingressos e Meus kits; situação de cada ingresso; "Abrir ingresso", PDF e cancelamento |
| HU-056 | Sem descrição do comprovante de entrada | Tela para o celular com QR grande, participante, sessão, portões, tipo, código curto e situação em texto; ingresso cancelado sem QR |

## Para decidir

1. **Vários cupons de kit na mesma compra.** A HU-164 diz que o cupom vale para "uma compra de um ingresso" e não acumula com outro cupom; a HU-165 diz "um cupom por ingresso". Quem tem 5 cupons de 100% compra 5 ingressos num pedido só (um cupom em cada) ou faz 5 compras?
2. **Participante nominal.** A HU-051 pede CPF e e-mail de cada participante, mas a decisão de 04/12 diz que nenhuma tela de compra pede CPF digitado. Para os outros participantes do pedido, pedir só nome e e-mail?
3. **Quantidade de kits por compra.** O comprador pode comprar mais de um kit no mesmo pedido?
4. **Cupom vazado** (fluxo de telas, 4.4 item 9). O titular pode cancelar um cupom não usado e gerar outro?
5. **Preço de referência do X%** (fluxo de telas, 4.4 item 2). O desconto percentual vale sobre o preço do lote no dia da compra?

## Falta no protótipo

- **Meus ingressos** (HU-060) e **Comprovante de entrada** (HU-056): só existem no wireframe B07.
- **Login e criação de conta** (HU-001, HU-002) e **página do evento completa** (HU-042): só wireframe.
