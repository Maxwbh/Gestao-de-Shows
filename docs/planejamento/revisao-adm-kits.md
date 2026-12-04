# Revisão · Administrador dos kits

Revisão de 04/12/2026 das [HUs](historias-de-usuario.md) do EP14 e relacionadas, do ponto de vista de quem administra os kits do Festival Expressar: cadastrar, vender, acompanhar, resolver problemas de cupom e fechar a conta.

## Jornada

| Passo | O que o administrador faz | HUs | Tela |
|---|---|---|---|
| 1 · Cadastrar o kit | Escolhe o evento, monta os itens (um cupom por item, com usos ou ilimitado, desconto e validade), revisa e salva | HU-160, 161 | K02 |
| 2 · Definir desconto pendente | Informa o X% antes da abertura da venda de ingressos; sem isso a venda de ingressos não abre | HU-162, 181 | K03, E01 |
| 3 · Abrir e fechar a venda de kits | Por botão ou por data; vê o motivo quando não pode abrir | HU-181, 147 | E01, K01 |
| 4 · Acompanhar | Vendidos, valor pago, usos gastos e restantes por desconto, descontos pendentes | HU-167, 182 | K01, E01, F01 |
| 5 · Cortesia via kit | Emite um kit sem cobrança para a conta de um comprador | HU-035, 163 | K01 |
| 6 · Resolver problemas | Busca o cupom, vê quem usou e regera o código vazado; reembolsa o kit sem uso | HU-183, 082, 175 | K08, F02, A04 |

## Corrigido nas HUs

| HU | Problema | Correção |
|---|---|---|
| HU-160 | Ainda falava em "quantidade de ingressos" por item e "5 × 100% + 10 × X%" | Cada item gera um cupom com usos (ou ilimitado); Kit Expressar = 100% com 5 usos + X% com 10 usos |
| HU-167 | Não havia como ver os pedidos de um kit nem chegar à ficha do cupom; kit sem cobrança sem indicação | Lista "Vendas do kit" (pedido, titular, situação, usos) com reenviar cupons, ficha do cupom e reembolso sem uso; "Buscar cupom"; kits sem cobrança contados como vendidos e indicados à parte |
| HU-182 | "Cupons ainda não usados" no caixa | Usos restantes por desconto; ilimitado à parte, sem total |

## Não alterar (decisões do usuário)

- Um cupom por item do kit, com usos ou ilimitado; cada uso vale 1 Inteira, em várias compras; qualquer pessoa com o código usa com a própria conta (HU-164).
- Kit com desconto a definir bloqueia a venda de ingressos; o prazo é sempre a abertura da venda de ingressos (HU-162).
- Kit sem cobrança conta como vendido (HU-035).
- Reembolso só do kit inteiro e só sem nenhum uso (HU-082).
- Cupom vazado: Regerar com motivo; o antigo fica Finalizado e o novo leva os usos restantes (HU-183).
- Sem taxa de conveniência no kit e nos ingressos com cupom de kit.

## Decidido (usuário, 04/12/2026)

1. **Editar kit depois de vendas:** só dados de venda — descrição, quantidade disponível e período de venda. Preço, itens, usos e desconto ficam travados; para outra condição, cria-se um novo kit (HU-160).
2. **Lotes de kit:** não existe lote, nem de kit nem de ingresso. O protótipo passa a ter um só "Kit Expressar 2026" (HU-160).
3. **Quem regera cupom:** Administrador e Produtor (HU-183).
4. **Lembrete de usos restantes:** e-mail ao titular 7 dias e 1 dia antes do fim das vendas, com códigos e usos restantes (HU-164, modelo na HU-173).

## Testes do administrador

1. Cadastrar o Kit Expressar com X a definir, tentar abrir a venda de ingressos (bloqueada), definir 20% e abrir.
2. Emitir um kit sem cobrança e conferir: vendidos +1, valor pago sem mudança, cupons na conta do comprador.
3. Buscar um cupom com 2 de 5 usos, regerar com motivo e conferir o antigo Finalizado, o novo com 3 usos e a auditoria.
4. Reembolsar um kit sem uso (aceito) e um com 1 uso (recusado).
5. Com o kit vendido, editar: descrição e quantidade mudam; preço, usos e desconto aparecem travados com o aviso.
6. Entrar como Produtor e regerar um cupom; entrar como Financeiro e não ver o botão.
