# Manuais do usuário

Manuais do Gestão de Shows, um por perfil, para a equipe da Escola de Dança Expressar e para quem compra. Os prints são da aplicação real, com os dados fictícios da demonstração (Festival Expressar, Mostra de Dança Contemporânea, a compradora Maria). Atualizado em 21/12/2026.

| Manual | Para quem | Começa em |
|---|---|---|
| [Administrador](administrador.md) | Quem configura o sistema: produtora, conta de recebimento, equipe, regras e textos | Meus eventos |
| [Produtor](produtor.md) | Quem monta e acompanha os eventos: ingressos, kits, cupons, cortesias, e-mails e portaria | Meus eventos |
| [Financeiro](financeiro.md) | Quem acompanha o dinheiro: recebimentos, reembolsos, conciliação e chargebacks | Recebimentos |
| [Portaria](portaria.md) | Quem confere os ingressos na entrada, pelo celular | Check-in |
| [Bilheteria](bilheteria.md) | Quem vende na porta, no dia da sessão | Bilheteria |
| [Cliente](cliente.md) | Quem compra ingressos e kits pelo site | Vitrine |

Dúvidas comuns de todos os perfis estão no [FAQ](faq.md).

## Em PDF

Para enviar ou imprimir, cada manual tem o seu PDF em [`pdf/`](pdf/): [índice](pdf/manuais-indice.pdf), [Administrador](pdf/manual-administrador.pdf), [Produtor](pdf/manual-produtor.pdf), [Financeiro](pdf/manual-financeiro.pdf), [Portaria](pdf/manual-portaria.pdf), [Bilheteria](pdf/manual-bilheteria.pdf), [Cliente](pdf/manual-cliente.pdf) e [FAQ](pdf/faq.pdf). Os links entre manuais levam ao PDF do outro manual.

Depois de mudar um manual, gere os PDFs de novo, na raiz do repositório (precisa do Node com o Playwright e de internet para baixar o Mermaid):

```bash
pip install markdown pillow
```

```bash
python3 docs/manuais/gerar_pdf.py
```

## Prints

Os prints dos manuais do Produtor e do Financeiro mostram o menu de cada perfil e ficam em `docs/imagens/manuais/`. Para refazer, com o servidor rodando com `CELERY_EAGER=1` sobre um banco recém-criado com `dados_demo`:

```bash
node docs/manuais/capturar.js http://localhost:8000 /tmp/prints-manuais
```

```bash
python3 prototipo/capturas/otimizar.py /tmp/prints-manuais docs/imagens/manuais
```

Os outros manuais usam os prints de [`docs/aplicacao`](../aplicacao/README.md#como-atualizar-os-prints), porque o menu é o mesmo (Administrador) ou não há menu do painel (Portaria, Bilheteria e Cliente).

## Quem pode o quê

| Ação | Administrador | Produtor | Financeiro | Portaria | Bilheteria |
|---|:-:|:-:|:-:|:-:|:-:|
| Configurações (produtora, conta, equipe, regras, textos, incentivo, carteira) | ✔ | | | | |
| Criar, publicar, adiar e cancelar eventos | ✔ | ✔ | | | |
| Kits, cupons, cortesias, e-mails, locais e entidades | ✔ | ✔ | | | |
| Participantes e borderô (consultar e exportar) | ✔ | ✔ | ✔ | | |
| Recebimentos e clientes e pedidos | ✔ | ✔ | ✔ | | |
| Reembolsos: decidir | ✔ | só vê | ✔ | | |
| Conciliação e chargebacks | ✔ | | ✔ | | |
| Check-in na portaria | ✔ | ✔ | | ✔ (só espetáculos vinculados) | |
| Venda na porta | ✔ | ✔ | | | ✔ (só espetáculos vinculados) |
| Desfazer entrada ou venda da porta a qualquer hora | ✔ | ✔ | | | (até 15 min) |

O Administrador cadastra cada usuário direto, sem convite. O perfil decide a abrangência. **Administrador**, **Produtor** e **Financeiro** têm abrangência **Sistema**: atuam em todos os espetáculos, cada um nas suas funções. **Portaria** e **Bilheteria** só atuam nos espetáculos vinculados no cadastro e precisam de pelo menos um.

## Como cada perfil chega à sua tela

```mermaid
flowchart LR
  C[Cadastro pelo Administrador] --> A[Link por e-mail: criar a senha]
  E[Entrar com e-mail e senha] --> P{Perfil}
  A --> P
  P -->|Administrador ou Produtor| ME[Meus eventos]
  P -->|Financeiro| RE[Recebimentos]
  P -->|Portaria| CK[Check-in]
  P -->|Bilheteria| BI[Bilheteria]
  P -->|Comprador| VI[Vitrine]
```

Quem é da equipe e está no site abre o menu do seu nome, no cabeçalho: **Minhas funções** diz o que a pessoa pode fazer e onde, e **Trocar área** leva de volta ao painel, à Portaria ou à Bilheteria, conforme as funções.

![Site com o menu da conta de quem é da equipe](../imagens/manuais/MAN-03-site-com-link-do-painel.png)
