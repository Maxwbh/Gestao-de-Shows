# Kit de campo da validação com pessoas

Material para conduzir as sessões do [roteiro de validação com pessoas](../validacao-com-pessoas.md). Tudo com dados fictícios; os participantes aparecem só como P1, P2…

| Arquivo | Para quê | Quantas cópias |
|---|---|---|
| [cartoes-tarefas.pdf](cartoes-tarefas.pdf) ([HTML](cartoes-tarefas.html)) | Um cartão por tarefa, com o texto que o facilitador lê e entrega, sem nomes de botões ou menus | 1 jogo do grupo por sessão |
| [ficha-observador.pdf](ficha-observador.pdf) ([HTML](ficha-observador.html)) | Uma folha por grupo, em paisagem: conclusão, tempo, nota de 1 a 7, erros e frases de cada tarefa, e as perguntas do fechamento | 1 por participante |
| [termo-gravacao.pdf](termo-gravacao.pdf) ([HTML](termo-gravacao.html)) | Autorização de gravação da tela e da voz (sem rosto), com a opção de não autorizar | 1 por participante, guardada à parte |
| [resultados-validacao.xlsx](resultados-validacao.xlsx) | Uma linha por pessoa e tarefa; as abas Resumo e Por tarefa calculam a taxa de conclusão, a nota média, o tempo médio e os problemas por gravidade | 1 por rodada |
| [cartaz-ficticio.png](cartaz-ficticio.png) | Imagem para a PR1 (a página do evento só fica pronta para publicar com uma imagem) | No aparelho do Produtor |
| `cartoes-portaria.html` | QR dos ingressos A, B e C e o gabarito do facilitador (PO1 a PO3) | Gerado pelo `preparar_validacao --sessao portaria --saida <pasta>` a cada sessão, porque os códigos mudam |

**Antes de cada sessão:** rode o `preparar_validacao` do perfil (seção 2 do roteiro), imprima os cartões do grupo, a ficha e o termo. Na sessão do comprador, entregue o e-mail e o CPF fictícios que o comando imprimiu.

**Depois de mudar as tarefas do roteiro**, gere o kit de novo, na raiz do repositório:

```bash
pip install openpyxl
```

```bash
python3 docs/planejamento/validacao/gerar_kit.py
```

O texto dos cartões, a ficha e a lista de tarefas da planilha vêm das tabelas da seção 4 do roteiro (o que está entre aspas é o que se lê para a pessoa). Com o Node e o Playwright, o script também gera os PDF.
