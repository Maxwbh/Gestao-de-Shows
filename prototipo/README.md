# Protótipo navegável

Fonte do protótipo de telas do Gestão de Shows, com a assinatura **Gestão de Shows · um projeto M&S do Brasil** (tema `msbrasil`, provisório: Tech Innovation até existir paleta oficial).

- Versão navegável: https://claude.ai/artifact/D22ZqddA3Fducb6osScVBQ (privada; compartilhar pelo menu Share).
- Fluxos e wireframes: [docs/planejamento/fluxo-de-telas.md](../docs/planejamento/fluxo-de-telas.md).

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
