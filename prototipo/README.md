# Protótipo navegável

Fonte do protótipo de telas do Gestão de Shows, com a identidade do [kit de marca M&S do Brasil v0.7](../marca/LEIAME.md) (proposta em validação):

- Marca endossada: o produto **Gestão de Shows** vem primeiro, no cabeçalho; o endosso "um projeto" + assinatura horizontal oficial (28 px, fundo claro) fica no rodapé.
- Cores funcionais do `tokens.css` (ação #1D4ED8, texto #0B1533, apoio #5F6C88, sucesso #047857, alerta #B54708, erro #B42318) e fonte Inter; títulos de página em Inter ExtraBold.
- O símbolo dos losangos é só da empresa e não é usado como símbolo do produto.

- Versão navegável: https://claude.ai/artifact/D22ZqddA3Fducb6osScVBQ (privada; compartilhar pelo menu Share).
- Fluxos e wireframes: [docs/planejamento/fluxo-de-telas.md](../docs/planejamento/fluxo-de-telas.md).

## Protótipo autônomo · kit M&S v0.7

Baixe [gestao-de-shows-prototipo.html](gestao-de-shows-prototipo.html) e abra no navegador. Use **Preencher exemplo** para testar o assistente, criar um cupom e ver o desconto na prévia do comprador. A assinatura, o favicon e os tokens vêm do kit v0.7, identificado no manual como proposta em validação.

## Quadros

| Arquivo | Telas | Seção do fluxo |
|---|---|---|
| `Main.dc.html` | T01 · Meus eventos | 1 |
| `Assistente.dc.html` | T02–T05 · Assistente de criação | 1 |
| `Publicado.dc.html` | T07 · Evento publicado | 1 |
| `MapaLocal.dc.html` | T03b · Mapa do local (setores, cota PCD, visão do comprador) | 2 |
| `MapaAssentos.dc.html` | T03c · Assentos numerados (modelo cinema) | 2 |
| `Cupons.dc.html` | C01–C04 · Cupons | 3 |
| `Kits.dc.html` | K01–K03 · Kits (administrador) | 5 |
| `KitsComprador.dc.html` | K04–K06 · Kits (comprador) | 5 |
| `canvas.json` | Posição e título de cada quadro no canvas | — |

## Observações

- Os arquivos `*.dc.html` são componentes do canvas de design (marcação `{{ }}`, `sc-for`, `sc-if` e uma classe `DCLogic`). Eles dependem do `support.js` do visualizador, que não faz parte deste repositório; por isso não abrem sozinhos no navegador. Use o link acima para navegar.
- Dados, preços e nomes são de exemplo.
- Ao alterar o protótipo, atualize também esta pasta para manter o histórico no Git.
