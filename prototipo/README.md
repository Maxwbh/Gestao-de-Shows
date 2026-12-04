# Protótipo navegável

Fonte do protótipo de telas do Gestão de Shows, com a identidade do [kit de marca M&S do Brasil v0.7](../marca/LEIAME.md), aprovada em 03/12/2026:

- Marca endossada: o produto **Gestão de Shows** vem primeiro, no cabeçalho; o endosso "um projeto" + assinatura horizontal oficial (28 px, fundo claro) fica no rodapé.
- Cores funcionais do `tokens.css` (ação #1D4ED8, texto #0B1533, apoio #5F6C88, sucesso #047857, alerta #B54708, erro #B42318) e fonte Inter; títulos de página em Inter ExtraBold.
- O símbolo dos losangos é só da empresa e não é usado como símbolo do produto.

- Versão navegável: https://claude.ai/artifact/D22ZqddA3Fducb6osScVBQ (qualquer pessoa com o link).
- **Abrir no computador:** baixe a pasta `prototipo` e abra [index.html](index.html) no navegador. Cada quadro `*.dc.html` também abre sozinho: o [`support.js`](support.js) desenha a tela com o mesmo renderizador das capturas ([`capturas/runtime.js`](capturas/runtime.js)). No GitHub os quadros aparecem só como código; as imagens atuais estão em [`docs/assets/telas/`](../docs/assets/telas/).
- Fluxos e wireframes: [docs/planejamento/fluxo-de-telas.md](../docs/planejamento/fluxo-de-telas.md).

## Protótipo autônomo · kit M&S v0.7

Baixe [gestao-de-shows-prototipo.html](gestao-de-shows-prototipo.html) e abra no navegador. Use **Preencher exemplo** para testar o assistente, criar um cupom e ver o desconto na prévia do comprador. A assinatura, o favicon e os tokens vêm do kit v0.7, aprovado em 03/12/2026 (o manual do kit ainda traz o selo "proposta em validação").

## Administração e cadastros

Baixe [administracao.html](administracao.html) e abra no navegador. A demonstração inclui busca, edição, situação dos cadastros e navegação para as telas de configurações, financeiro, relatórios, operação e portaria. [Fluxos e matriz de cobertura](../docs/planejamento/administracao.md).

## Imagens das telas

Cada tela tem um PNG em [`docs/assets/telas/`](../docs/assets/telas/), com o código da tela no nome (`E01.png`, `S02.png`…). As imagens aparecem nas HUs, logo antes dos critérios de aceite. As telas de [administracao.html](administracao.html) ficam em [`docs/assets/telas/adm/`](../docs/assets/telas/adm/) e aparecem nas HUs em um bloco próprio, "Demonstração da administração". Para gerar de novo depois de mudar um quadro, veja [`capturas/`](capturas/README.md).

## Quadros

| Arquivo | Telas | Seção do fluxo |
|---|---|---|
| `Main.dc.html` | T01 · Meus eventos | 1 |
| `Assistente.dc.html` | T02–T06 · Assistente de criação em 4 etapas (Básico com carrossel de imagens, Data e local com sessões, Ingresso com formulário completo e modelos Gratuito, Inteira + Meia e Só inteira; cada ingresso tem um preço único, editável depois pelo administrador com registro na auditoria, Revisar e publicar com checklist em dois grupos, vendas e cupom com "Vale para") e prévia | 1 |
| `Publicado.dc.html` | T07 · Evento publicado | 1 |
| `Cupons.dc.html` | C01–C04 · Cupons (lista com filtro por tipo: promocionais e cortesias emitidas no painel do evento; captura extra `C01-cortesia`) | 2 |
| `Kits.dc.html` | K01–K03, K08 · Kits (administrador; cada item do kit gera 1 cupom por kit vendido, com usos ou ilimitado: `K02-ilimitado`; emitir sem cobrança para a conta de um comprador, capturas `K01-emitir` e `K01-emitir-sem-conta`; um kit só por condição; cenário "Antes da abertura da venda de ingressos (01/11)" com o X% do Kit Expressar 2026 a definir, que bloqueia a venda de ingressos: `K01-filtro`, `K03`, `K03-vazio`); `K02-editar`: editar kit com vendas muda só nome, descrição, kits à venda e período de venda (preço, cupons, usos, desconto e período de uso dos cupons travados; outra condição = novo kit); K08 Buscar cupom de kit (botão na K01: titular, usos e situação Disponível, Esgotado, Finalizado ou Cancelado) e Regerar cupom vazado, por Administrador ou Produtor, com motivo obrigatório (`K08-regerar`, `K08-regerado`: o antigo fica Finalizado e o titular recebe um novo código com os usos restantes) | 4 |
| `KitsComprador.dc.html` | K04–K07 · Kits (comprador), com o menu do comprador (Eventos · Meus kits · Meus ingressos · conta "Carlos ▾"): K04 kits do festival (compra com quantidade, Pix aguardando pagamento e confirmação; capturas `K04-quantidade`, `K04-aguardando`, `K04-confirmado`, `K04-encerrada`), K05 Meus kits (um cartão por cupom: código, desconto, saldo de usos com barra, "Usar cupom", copiar código ou link, enviar, e a lista de usos com data, quem usou, sessão e pedido; contato da organização para problema com cupom; `K05-antes-abertura`; `K05-regerado` com o código antigo Finalizado e o novo código com os usos restantes), K06 Compra de ingressos em 3 etapas com total sempre visível e Voltar: 1 Ingressos (sessão com disponibilidade, tipo e quantidade, "Tenho um cupom" em cada Inteira, com o mesmo código em várias Inteiras até o saldo; `K06`, `K06-varios-cupons` com 3 Inteiras no mesmo cupom, `K06-cinco` com 5 ingressos e 2 cupons, `K06-sem-usos`, `K06-esgotado`), visitante com carrinho gravado e sem reserva, que entra para usar cupom ou continuar (`K06-visitante`), 2 Participantes com nome e e-mail por ingresso e reserva de 5 min (`K06-participantes`), 3 Pagamento (`K06-pagamento`, Pix aguardando pagamento com QR Code e vencimento `K06-pix`, total R$ 0,00 com Confirmar ingresso `K06-gratuito`) e Compra confirmada (`K06-confirmado`); disputa pelo último uso do cupom, sem cobrança e com o ingresso no carrinho sem o cupom (`K06-ultimo-uso`); K07 cartão em 10x na etapa 3 (`K07-meia`, `K07-deslogado` com o cupom do link guardado até entrar) | 4 |
| `Comprador.dc.html` | B01, B08, B09 · Comprador: B01 Eventos (vitrine com busca; `B01-deslogado`, `B01-conta`), B08 Meus ingressos (próximos e anteriores, situação de cada ingresso, Comprovante de pagamento separado; `B08-pix`, `B08-emitindo`, `B08-comprovante`), B09 Ingresso para entrada no celular com QR Code (`B09-meia`, `B09-usado`, `B09-cancelado`); ingresso salvo no aparelho e cenário sem internet (`B08-offline`, `B09-offline`) | 4 |
| `Configuracoes.dc.html` | S01–S08 · Produtora e taxa de conveniência, conta de recebimento (banco único para Pix, cartão até 12x e boleto; meios aceitos separados para kits e ingressos), regras de venda, políticas, modelos de e-mail (inclui o lembrete de usos restantes do kit, 7 e 1 dia antes do fim das vendas, com as variáveis `{cupons_restantes}` e `{fim_vendas}`), equipe, perfis, auditoria e LGPD | Administração |
| `Cadastros.dc.html` | A01, A02, A04 · Locais (nome, endereço e capacidade), tipos de entrada, clientes e pedidos | Administração |
| `Financeiro.dc.html` | F01–F03 · Recebimentos e resultado, reembolsos, conciliação | Administração |
| `PainelEvento.dc.html` | E01–E06 · Visão geral (preço e vendidos por ingresso), participantes, cortesias, perguntas, adiar/cancelar, equipe da portaria | Operação |
| `Relatorios.dc.html` | R01 · Catálogo de relatórios (vendas por dia, sessão e tipo) e prévia de check-in | Operação |
| `Portaria.dc.html` | P01–P08 · Portaria com seletor "Ver como: Operador \| Responsável". Operador (celular, Leitor 1): P01 Ler QR, P02 meia-entrada, P03 Buscar ingresso (`P03-confirmar`), P04 Confirmar sessão; estados `P01-outra-sessao`, `P01-ja-usado` (dois leitores), `P01-sem-conexao`, `P01-consultando`, `P01-ja-confirmada`, `P01-revogado`. Responsável (Administrador ou Produtor): P05 Visão geral (contagem por sessão), P06 Equipe, P07 Ocorrências, P08 Testar leitor | Operação |
| `canvas.json` | Posição e título de cada quadro no canvas | — |

## Observações

- Todas as telas do administrador usam o mesmo menu: Eventos · Cupons · Kits · Cadastros · Financeiro · Relatórios · Configurações. O mapa menu × telas × HUs está nas [histórias de usuário](../docs/planejamento/historias-de-usuario.md#mapa-da-administração-menu--telas--hus).

- Os arquivos `*.dc.html` são componentes do canvas de design (marcação `{{ }}`, `sc-for`, `sc-if` e uma classe `DCLogic`). Eles dependem do `support.js` do visualizador, que não faz parte deste repositório; por isso não abrem sozinhos no navegador. Use o link acima para navegar.
- Dados, preços e nomes são de exemplo. Cada sessão tem 1 ingresso do espetáculo (Inteira R$ 80,00 · Meia R$ 40,00, valores fictícios), sem lugar marcado, com 600 lugares.
- Mapa do espaço, setores e lugares numerados ficam para a Release 3; o material está na branch `release-3-mapa-setores`.
- Ao alterar o protótipo, atualize também esta pasta para manter o histórico no Git.
