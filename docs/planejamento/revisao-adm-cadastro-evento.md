# Revisão detalhada · ADM · Cadastro de Evento

Revisão estática das [HUs](historias-de-usuario.md), dos [fluxos](fluxo-de-telas.md), do [assistente do canvas](../../prototipo/Assistente.dc.html), do [HTML autônomo](../../prototipo/gestao-de-shows-prototipo.html) e da [Administração](../../prototipo/administracao.html). Os achados descrevem o material de planejamento e demonstração. A homologação em navegador, com produtores e com o backend Django, é uma etapa posterior.

## Escopo de referência

O caso Expressar tem sessões em 19 e 20/12/2026. O MVP usa entrada livre, um ingresso do espetáculo nas modalidades Inteira e Meia e estoque independente por sessão. O fluxo coloca mapa, setores e lugares numerados na Release 3. Kits pertencem ao evento e seus cupons podem ser usados na sessão escolhida, conforme disponibilidade e janela de ingressos. A capacidade dos kits vendidos é acompanhada por indicador, sem bloqueio de lugares (HU-015 e HU-181).

## Achados e correções propostas

| Prioridade | Tela e HUs | Evidência | Correção verificável |
|---|---|---|---|
| P0 | T01 → T02 · HU-010, 011, 140, 141 | Na demonstração ADM, “Abrir assistente” aponta para um HTML único sem identificador do evento. O formulário genérico oferece Estágio como campo editável. | Separar “Criar evento”, “Continuar rascunho” e “Abrir painel”. Usar ID estável e preservar o registro escolhido. Alterar o estágio apenas por ação autorizada e auditada. |
| P0 | T02/T03 · HU-010, 015, 140 | No canvas, o checklist considera nome, categoria, sessões e local sempre válidos. O HTML autônomo tem apenas um par início/fim, enquanto a HU-015 exige várias sessões no MVP. | Usar uma lista editável de sessões com ID, início, fim, fuso e capacidade. O quadro de revisão deve derivar dos dados preenchidos. Exibir a sessão específica que precisa de correção. |
| P0 | T03 · HU-020, 015 | O HTML recebe local, endereço e capacidade em campos livres e independentes. O fluxo define capacidade da sessão limitada pelo local. | Selecionar local cadastrado e mostrar seu limite em cada sessão. Permitir cadastrar local no contexto e voltar à mesma sessão com a seleção aplicada. Ao trocar o local, revalidar capacidade e mostrar as sessões afetadas. |
| P0 | T04 · HU-015, 030, 031, 032, 144 | No canvas, “Adicionar ingresso” concatena Inteira e Meia fixas a cada clique. “Gerar lotes” concatena três lotes prontos sem usar os parâmetros preenchidos. No autônomo, os preços de Inteira e Meia são independentes. | Mostrar um ingresso do espetáculo, com modalidades e lotes. Calcular a Meia pela regra cadastrada quando aplicável. Gerar prévia a partir dos parâmetros e substituir ou acrescentar lotes mediante escolha explícita. Validar preço, capacidade e configuração de modalidades antes de salvar. |
| P0 | T05 · HU-007, 012, 143 | O canvas marca a conta como pronta ao clicar em “Configurar agora”, e exige a conta para qualquer ingresso. O HTML autônomo só verifica a validade básica dos formulários. | Ler o estado real da conta. Para oferta paga, abrir a configuração e verificar resultado ao retornar. Em evento gratuito, aceitar a publicação conforme HU-012. Incluir ofertas pagas de kit na definição explícita dos bloqueios de recebimento. |
| P0 | T05/T07 · HU-012, 147, 181 | A publicação do canvas navega para T07. A HU-181 distingue venda de kits, venda de ingressos e evento publicado. | Exibir os três estados separadamente, com datas e fuso quando houver. Publicar com as vendas fechadas deve mostrar “Vendas em breve”. Após publicar, abrir o painel do evento efetivamente publicado e mostrar o link persistido. |
| P0 | T02–T05 · HU-141 | O autônomo salva um único estado em localStorage e ignora falhas. O canvas inicia com estado local de demonstração. | Salvar cada evento por ID no servidor. Exibir “Salvando”, “Salvo às …” e “Falha ao salvar”. Permitir tentar novamente sem limpar a tela. Em edição concorrente, mostrar conflito e preservar os dados da aba para recuperação. |
| P1 | T05/C02 · HU-130, 134 | No canvas, salvar cupom usa o código do estado da demonstração. O desconto preenchido precisa compor a prévia e a confirmação. | Vincular o cupom ao evento atual, validar código e desconto e mostrar vigência, saldo e elegibilidade antes de salvar. Ao voltar, manter a revisão e listar o cupom salvo. Link promocional fica disponível conforme a publicação. |
| P1 | T06 · HU-142 | A prévia autônoma mostra dados básicos e preço, mas não valida a apresentação de múltiplas sessões e das duas vendas. | Mostrar o que o comprador verá para cada sessão, regras, visibilidade e situação de vendas. Identificar o modo de prévia e bloquear compra. Oferecer visualização em largura de celular. |
| P1 | E05 · HU-017, 018 | Fluxo de exceção precisa distinguir alteração de uma sessão de cancelamento do evento inteiro. | Exibir sessão, pedidos, cupons e pagamentos afetados antes de confirmar. Preservar o histórico de datas, motivo e responsável. Encaminhar comunicações e devoluções conforme as regras da operação. |

> Atualizado em 04/12/2026:
> - T03: o canvas agora valida sessões repetidas no checklist. Nome e categoria continuam marcados como válidos sempre.
> - T04: os modelos preenchem o formulário do ingresso, e a Meia segue a regra cadastrada. "Gerar lotes" calcula a prévia com os parâmetros (arredondar, virada ao esgotar, por data ou o que vier primeiro), pede para substituir ou acrescentar quando já há lotes e bloqueia se a soma passar da capacidade da sessão.
> - T05: o checklist tem dois grupos (HU-143): "Para publicar" (nome e categoria, imagem, sessões e local), que bloqueia a publicação, e "Para abrir as vendas" (conta de recebimento, ao menos 1 kit, ao menos 1 ingresso), que não bloqueia. A conta bloqueia só a abertura da venda de kits e, com ingresso pago, a de ingressos (HU-012). O canvas ainda marca a conta como pronta ao clicar no link de Configurações, sem ler o estado real.
> - T02–T05: o salvamento do rascunho por ID de evento continua em aberto no protótipo.
> - T05/T07: a revisão mostra venda de kits e venda de ingressos separadas, e o Painel do evento (E01) mostra os três estados. "Vendas em breve" aparece na prévia.
> - Regra 6: não há "direito de resgate". Depois de fechar a venda de kits, os cupons já vendidos seguem a própria validade na compra de ingressos (HU-161, HU-165).

## Organização recomendada do assistente

| Etapa | Conteúdo principal | Componente de UX |
|---|---|---|
| T01 · Meus eventos | Busca, estágio, próxima sessão, status das vendas e atualização do rascunho | Lista com ação por registro e filtros preservados ao voltar |
| T02 · Básico | Nome, categoria, descrição, capa e opções editoriais | Campos com erro associado, miniatura da capa e status de salvamento |
| T03 · Sessões e local | Local cadastrado e lista de sessões com data, hora, fuso e capacidade | Cartões repetíveis com ação “Adicionar sessão” e total de sessões visível |
| T04 · Ingresso | Inteira, Meia, capacidade por sessão, lotes e janelas de venda | Resumo de capacidade por sessão e prévia de lotes antes da aplicação |
| T05 · Revisão | Resumo, visibilidade, conta de recebimento, publicação e cupom opcional | Checklist separado por bloqueios e recomendações, com foco no campo corrigido |
| T06/T07 · Prévia e resultado | Página pública simulada ou confirmação com link e próximos passos | Prévia responsiva e painel com estados distintos de publicação, kits e ingressos |

## Regras que devem ser testadas na implementação

1. **Duas sessões independentes.** Ao vender uma Inteira e uma Meia na primeira sessão, reduzir duas unidades apenas no estoque daquela sessão. A segunda sessão conserva a capacidade original.
2. **Capacidade compartilhada.** Limites por modalidade e lote operam dentro do estoque da sessão. Uma tentativa simultânea pela última unidade confirma no máximo uma reserva. A quantidade de Meias configurada não amplia a capacidade física.
3. **Capacidade do local.** Para local de 600 lugares, rejeitar sessão configurada com 601 e manter o formulário preenchido. Após trocar o local por outro menor, indicar as sessões que excedem o novo limite.
4. **Rascunho e retomada.** Criar dois eventos, editar um e voltar à lista. Cada rascunho mantém os próprios dados e a etapa atual. Uma falha de gravação não deve exibir “Salvo”.
5. **Checklist e permissões.** Um produtor autorizado resolve a pendência na etapa correta. Se a configuração de recebimento mudar depois da revisão, a publicação revalida pelo servidor. Um perfil sem permissão recebe recusa e o estado permanece inalterado.
6. **Publicação e vendas.** Publicar com as duas vendas fechadas. Abrir kits sem abrir ingressos. Fechar kits após uma venda e verificar que o direito de resgate permanece e respeita a janela de ingressos.
7. **Reenvio de publicação.** Duplo clique, atraso ou atualização da página resultam em uma publicação para o mesmo evento e uma URL estável.
8. **Usabilidade.** Criar evento e recuperar um erro pelo celular e pelo teclado. Identificar o campo com erro por texto, recuperar o foco após dialogar e ler o estado da publicação sem depender de cores.

## Pontos de produto para fechar

- ~~**Publicação informativa ou venda antecipada de kits.**~~ **Decidido em 04/12/2026:** a venda de kits vem antes da venda de ingressos, então o ingresso não precisa estar configurado para publicar e vender kits. Calendário comum: kits abrem ~90 dias antes, por ~30 dias; ingressos abrem 30 a 40 dias antes. O checklist (HU-143) ficou em dois grupos: "Para publicar" e "Para abrir as vendas"; HU-012, HU-147 e HU-181 atualizadas.
- **Configuração por sessão.** Definir quais dados podem ser comuns (preço, modalidades, lotes) e quais podem ser substituídos em uma sessão. A HU-015 exige estoque independente.
- **Alterações depois de vendas.** Definir se troca de local e diminuição de capacidade seguem o mesmo fluxo de adiamento e como tratar pedidos ativos. O protótipo deve mostrar impacto antes de confirmar.
  > Atualizado em 04/12/2026: decidido. Ao salvar troca de local, redução de capacidade ou mudança de data, o sistema mostra aviso; se a nova capacidade for menor que os ingressos já comprados na sessão, mostra aviso importante com quantos excedem. O sistema não remaneja nem reembolsa sozinho; o administrador trata fora do sistema (HU-015, HU-017, HU-020).
- **Agendamento.** Conectar a publicação programada da HU-147 com os estados independentes da HU-181, incluindo prioridade de fechamento manual e comportamento quando a data programada chega antes da publicação.

A primeira validação deve percorrer T01 → T07 com o caso Expressar, reabrir o rascunho, bloquear uma configuração inválida e publicar com vendas fechadas. A implementação em Django deve usar o mesmo serviço de validação para montar o checklist e confirmar a publicação.

## Referência: Odoo 20 (Eventos · Múltiplos horários)

Comparação feita em 04/12/2026 com a documentação oficial do Odoo 20 (não executada em instância). Melhorias adotadas no protótipo:

| Ideia do Odoo | Como ficou no Gestão de Shows |
|---|---|
| Um evento com vários horários (Multiple Slots) | Lista de sessões no assistente (T03), cada uma com capacidade própria (HU-015) |
| Limite geral por horário + limite por tipo de ingresso, combinados | Capacidade da sessão é o limite geral; o máximo de Meias vale dentro dele e não reserva lugares (T04, HU-015/HU-032) |
| Comprador escolhe o horário antes do ingresso | Prévia (T06) e compra mostram as sessões com a disponibilidade antes de Inteira/Meia (HU-142) |
| Publicar no site é um controle próprio | Painel (E01) com três estados: Página do evento, Venda de kits e Venda de ingressos (HU-181) |

O Odoo não tem o fluxo de kit vendido antes com cupons individuais; essa parte continua sendo regra própria (EP14 e HU-181).
