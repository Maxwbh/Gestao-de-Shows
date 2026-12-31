# Revisão · ADM · Cadastro de Evento

Revisão das [HUs](historias/README.md), do [fluxo de telas](fluxo-de-telas.md), do [assistente](../../prototipo/canvas/Assistente.dc.html), do [Painel do evento](../../prototipo/canvas/PainelEvento.dc.html) e da [Administração](../../prototipo/administracao/administracao.html). Situação em 04/12/2026. A homologação em navegador, com produtores e com o backend Django, é uma etapa posterior.

## Escopo de referência

Caso Expressar: sessões em 19 e 20/12/2026, UNIFEMM com 600 lugares por sessão. O MVP tem entrada livre, um ingresso do espetáculo (Inteira e Meia) e estoque independente por sessão. A venda de kits abre antes da venda de ingressos; os cupons de kit valem na sessão escolhida, dentro da janela de ingressos, sem reservar lugar ([HU-015](historias/EP02-gestao-de-eventos/HU-015-multiplas-sessoes.md), [HU-181](historias/EP14-kits-de-ingressos-e-cupons-de-kit/HU-181-abrir-e-fechar-a-venda-de-kits.md)).

## Situação dos achados

| Tela e HUs | Achado | Situação |
|---|---|---|
| T01 · [HU-011](historias/EP02-gestao-de-eventos/HU-011-status-do-evento.md), 141 | Criar evento, continuar rascunho e abrir painel eram a mesma ação | **Feito.** "Meus eventos" separa "Criar evento", "Continuar rascunho" (com etapa e "Salvo às …") e "Abrir painel" |
| T02/T03 · [HU-010](historias/EP02-gestao-de-eventos/HU-010-criar-evento.md), 015, 140, 143 | O checklist considerava nome, categoria e sessões sempre válidos | **Feito.** O checklist é calculado com os dados; cada pendência diz o que falta e abre a etapa com o campo marcado. "Voltar à revisão" volta direto ao ⓸ |
| T03 · [HU-015](historias/EP02-gestao-de-eventos/HU-015-multiplas-sessoes.md), 020 | Capacidade da sessão sem limite do local | **Feito.** ~~Capacidade por sessão é um campo único do evento~~ **Substituído em 09/12/2026:** cada sessão escolhe o local; o local tem a capacidade máxima e o evento tem a sua capacidade em cada local (não passa da do local). Acima do local fica em vermelho e o checklist aponta o campo |
| T04 · [HU-030](historias/EP04-ingressos/HU-030-tipos-de-ingresso.md), 032, 144 | "Adicionar ingresso" não usava os parâmetros | **Feito.** Modelos preenchem o formulário; a Meia segue a regra cadastrada. O gerador de lotes saiu: não existe lote (04/12/2026) |
| T05 · [HU-007](historias/EP01-contas-e-permissoes/HU-007-conta-de-recebimento-e-meios-de-pagamento.md), 012, 143 | Conta de recebimento exigida para qualquer ingresso | **Feito.** Checklist em dois grupos: "Para publicar" (bloqueia) e "Para abrir as vendas" (não bloqueia) |
| T05/E01 · [HU-012](historias/EP02-gestao-de-eventos/HU-012-publicar-evento.md), 147, 181 | Publicação e vendas misturadas | **Feito.** Três estados separados (página, kits, ingressos) com Agendada, Aberta ou Fechada, data em texto e motivo do bloqueio; "Abrir só a venda de kits" |
| T02–T05 · [HU-141](historias/EP02-gestao-de-eventos/HU-141-salvamento-automatico-de-rascunho.md) | Falha de salvamento ignorada | **Feito no protótipo** (aviso "Falha ao salvar" com "Tentar novamente"). **Implementação:** salvar por ID do evento no servidor e tratar edição concorrente |
| T05 · [HU-007](historias/EP01-contas-e-permissoes/HU-007-conta-de-recebimento-e-meios-de-pagamento.md) | O link "Configurar agora" marca a conta como pronta sem ler o estado real | **Limitação do protótipo.** Na implementação, ler o estado real da conta e revalidar no servidor ao publicar e ao abrir cada venda |
| T05/C02 · [HU-130](historias/EP10-marketing-e-comunicacao/HU-130-criacao-rapida-de-cupom.md), 134 | Cupom da revisão usava código fixo | **Implementação:** vincular ao evento atual, validar código e desconto e listar o cupom salvo na revisão |
| T06 · [HU-142](historias/EP02-gestao-de-eventos/HU-142-pre-visualizacao-da-pagina-do-evento.md) | Prévia sem sessões, estado das vendas e celular | **Feito.** Sessões com disponibilidade, "Vendas em breve" e alternância Computador/Celular |
| E05 · [HU-017](historias/EP02-gestao-de-eventos/HU-017-adiar-evento.md), 018 | Adiar uma sessão × cancelar o evento | **Feito.** O diálogo mostra o que é afetado; kit só é reembolsado se nenhum uso dos cupons foi feito |

## Não alterar (decisões do usuário)

- Publicar não exige ingresso; a venda de kits vem antes (kits ~90 dias antes, por ~30 dias; ingressos 30 a 40 dias antes). O calendário é editável.
- Checklist em dois grupos: "Para publicar" (nome e categoria, imagem, sessões e local) e "Para abrir as vendas" (conta testada, 1 kit, 1 ingresso).
- Máximo de Meias começa vazio; abaixo de 40% é só alerta.
- Mudança depois de vendas (local ou data da sessão, capacidade do evento no local) mostra aviso; capacidade menor que os ingressos comprados mostra aviso importante. O administrador trata fora do sistema.
- Kit com desconto a definir bloqueia a abertura da venda de ingressos, manual ou agendada, até o administrador definir o desconto ([HU-162](historias/EP14-kits-de-ingressos-e-cupons-de-kit/HU-162-desconto-a-definir.md), [HU-181](historias/EP14-kits-de-ingressos-e-cupons-de-kit/HU-181-abrir-e-fechar-a-venda-de-kits.md)). O prazo é sempre a abertura da venda de ingressos; com ela aberta, não se cria kit "a definir"; definido depois da data agendada, a confirmação oferece "Abrir a venda de ingressos agora".
- Fechamento manual tem prioridade sobre o agendamento. "Abrir venda" manual vale mesmo depois do fim do período; só é bloqueado com evento em rascunho.
- Cadastro de local completo ([HU-020](historias/EP03-local-do-evento/HU-020-cadastro-de-locais.md)), inclusive fuso horário.
- Cada sessão muda data, hora e local (local por sessão desde 09/12/2026); ingresso, preços e Meia são do evento e valem para todas. A capacidade é do evento em cada local, até a capacidade máxima do local ([HU-015](historias/EP02-gestao-de-eventos/HU-015-multiplas-sessoes.md)). O estoque é independente por sessão.

## Pendente

Nenhum ponto de produto em aberto no cadastro de evento. Restam só os itens marcados como **Implementação** acima.

## Regras a testar na implementação

1. **Duas sessões independentes.** Vender uma Inteira e uma Meia na primeira sessão reduz duas unidades só nela; a segunda conserva a capacidade.
2. **Capacidade compartilhada.** O máximo de Meias opera dentro do estoque da sessão (não existe lote, 04/12/2026). Duas tentativas pela última unidade confirmam no máximo uma reserva.
3. **Capacidade do local.** Local de 600 lugares recusa sessão com 601 e mantém o formulário. Trocar por local menor aponta as sessões que excedem.
4. **Rascunho e retomada.** Dois rascunhos mantêm dados e etapa próprios. Falha de gravação nunca mostra "Salvo".
5. **Checklist e permissões.** Se a conta de recebimento mudar depois da revisão, o servidor revalida ao publicar. Perfil sem permissão recebe recusa e nada muda.
6. **Publicação e vendas.** Publicar com as duas vendas fechadas; abrir kits sem abrir ingressos; fechar kits depois de vendas e conferir que os cupons vendidos seguem a própria validade.
7. **Publicação repetida.** Duplo clique, atraso ou recarga geram uma publicação e uma URL estável.
8. **Usabilidade.** Criar evento e corrigir um erro pelo celular e pelo teclado; o erro é identificado por texto e o estado da publicação não depende só de cor.

## Referência: Odoo 20 (Eventos · Múltiplos horários)

Comparação de 04/12/2026 com a documentação oficial do Odoo 20 (sem instância executada).

| Ideia do Odoo | Como ficou no Gestão de Shows |
|---|---|
| Um evento com vários horários | Lista de sessões no assistente (T03), cada uma com capacidade própria ([HU-015](historias/EP02-gestao-de-eventos/HU-015-multiplas-sessoes.md)) |
| Limite geral por horário + limite por tipo de ingresso | Capacidade da sessão é o limite geral; o máximo de Meias vale dentro dele e não reserva lugares ([HU-015](historias/EP02-gestao-de-eventos/HU-015-multiplas-sessoes.md), [HU-032](historias/EP04-ingressos/HU-032-meia-entrada.md)) |
| Comprador escolhe o horário antes do ingresso | Prévia e compra mostram as sessões com disponibilidade antes de Inteira/Meia ([HU-142](historias/EP02-gestao-de-eventos/HU-142-pre-visualizacao-da-pagina-do-evento.md)) |
| Publicar no site é um controle próprio | Painel (E01) com três estados: página, venda de kits e venda de ingressos ([HU-181](historias/EP14-kits-de-ingressos-e-cupons-de-kit/HU-181-abrir-e-fechar-a-venda-de-kits.md)) |

O Odoo não tem kit vendido antes com cupons de vários usos; essa regra é própria (EP14, [HU-181](historias/EP14-kits-de-ingressos-e-cupons-de-kit/HU-181-abrir-e-fechar-a-venda-de-kits.md)).
