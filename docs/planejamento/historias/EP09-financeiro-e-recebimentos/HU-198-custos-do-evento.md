# HU-198 — Custos do evento · S · NV

[Índice das HUs](../README.md) · [EP09 — Financeiro e Recebimentos](README.md)

**Como** produtor ou financeiro, **quero** lançar os custos do evento e dizer quem paga cada um (kit, ingressos ou patrocínio), **para** saber quanto cada fonte de receita precisa cobrir.

> **Origem (usuário, 31/12/2026):** a escola explicou às famílias como divide os custos do festival. O kit paga figurino, recreadores e segurança externa. Os ingressos pagam som, iluminação, aluguel do teatro e decoração interna. Os extras dependem de patrocínio. Essa explicação é **insumo interno da M&S** para melhorar o sistema e não vai para páginas ou textos públicos. **Roadmap: Release 2.**

**Critérios de aceite**
- **Só administração:** a tela fica em `Financeiro › Custos`, por evento. Só os perfis com permissão de financeiro veem e editam. Nada aparece para o comprador, na página do evento ou na vitrine de kits.
- **Lançamento:** cada custo tem descrição, categoria, **fonte que cobre** (Kit, Ingressos, Patrocínio ou Escola), valor previsto, valor realizado (opcional), data de vencimento (opcional) e observação. Exemplo: "Aluguel do teatro · Espaço · Ingressos · previsto R$ 12.000,00".
- **Categorias como cadastro:** as categorias (ex.: Som, Iluminação, Espaço, Figurino, Equipe de apoio, Segurança, Decoração) vêm de um cadastro da administração, não de uma lista fixa. O cadastro segue as regras gerais dos cadastros ([HU-177](../EP15-cadastros-da-administracao/HU-177-regras-gerais-dos-cadastros.md)). Os exemplos são configurações possíveis.
- **Extra ligado a patrocínio:** um custo da fonte Patrocínio pode ser marcado como **extra**, ou seja, só acontece se o patrocínio vier. Ex.: "Efeito de voo no palco". A situação do extra é "Confirmado" ou "Depende de patrocínio".
- **Totais:** a tela soma o previsto e o realizado por fonte e por categoria, com o total do evento.
- **Evento sem data:** os custos podem ser lançados enquanto o evento só está idealizado, antes de ter sessão, data ou local.
- **Exportação:** CSV com os lançamentos e os totais por fonte.
- **Trilha:** criar, alterar e excluir um custo ficam registrados com quem fez e quando.
- **Sem dados pessoais:** nenhum lançamento guarda CPF ou dados de comprador. Fornecedor é só um nome livre.

**Fora desta HU**
- Pagar fornecedores, emitir ou anexar notas fiscais e conciliar com o extrato do banco.
- Taxas do banco: continuam fora do produto (decisão do usuário, 04/12/2026).

**Ligações:** o resultado por fonte está na [HU-199](HU-199-resultado-do-evento.md); o simulador de preço usa estes custos na [HU-200](HU-200-simulador-de-preco.md).
