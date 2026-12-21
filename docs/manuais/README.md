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
| Check-in na portaria | ✔ | ✔ | | ✔ (só eventos liberados) | |
| Venda na porta | ✔ | ✔ | | | ✔ |
| Desfazer entrada ou venda da porta a qualquer hora | ✔ | ✔ | | | (até 15 min) |

Além do perfil, o Administrador pode limitar uma pessoa a alguns eventos. Sem eventos marcados, ela vê todos.

## Como cada perfil chega à sua tela

```mermaid
flowchart LR
  C[Convite por e-mail] --> A[Aceitar e criar a senha]
  E[Entrar com e-mail e senha] --> P{Perfil}
  A --> P
  P -->|Administrador ou Produtor| ME[Meus eventos]
  P -->|Financeiro| RE[Recebimentos]
  P -->|Portaria| CK[Check-in]
  P -->|Bilheteria| BI[Bilheteria]
  P -->|Comprador| VI[Vitrine]
```

Quem é da equipe e está no site vê o link **Painel** no cabeçalho, que leva de volta à sua tela.

![Site com o link Painel para quem é da equipe](../imagens/manuais/MAN-03-site-com-link-do-painel.png)
