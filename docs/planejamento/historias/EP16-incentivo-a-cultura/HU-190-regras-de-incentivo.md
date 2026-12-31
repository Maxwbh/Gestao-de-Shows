# HU-190 — Regras de incentivo · S · NV

[Índice das HUs](../README.md) · [EP16 — Incentivo à cultura](README.md)

**Como** administrador, **quero** cadastrar as regras de cada lei de incentivo, **para** que o evento incentivado siga os percentuais, tetos e obrigações daquela lei sem depender de alteração no sistema.

<!-- app -->
**Na aplicação** (21/12/2026, [o que já foi desenvolvido](../../../aplicacao/README.md)): `Configurações › Regras de incentivo`, só para o Administrador: a Lei Rouanet vem pré-carregada e editável, com cotas, marcas, texto de crédito e o aviso para conferir o texto oficial. Os eventos já marcados guardam a cópia da regra. As imagens oficiais das marcas são enviadas pelo administrador. Desde 22/12/2026 (plano de UX, B8): a edição de uma regra existente vira **rascunho**, com **prévia** do que muda (campos, cotas e marcas, e quantos eventos continuam na versão atual). **Publicar** cria a versão seguinte, e **Descartar** volta à versão publicada. O evento guarda a versão em que foi marcado e o histórico registra cada etapa. Teste: [`test_incentivo.test_rascunho_previa_e_publicacao`](../../../../app/tests/test_incentivo.py).

<a href="../../../imagens/aplicacao/APP-134-regra-lei-rouanet.png"><img src="../../../imagens/aplicacao/APP-134-regra-lei-rouanet.png" alt="Regra da Lei Rouanet" width="720"></a>
<!-- /app -->

**Critérios de aceite**
- `Configurações › Regras de incentivo` lista as regras com nome, órgão, norma de referência e situação (ativa ou inativa). Segue as regras gerais dos cadastros ([HU-177](../EP15-cadastros-da-administracao/HU-177-regras-gerais-dos-cadastros.md)).
- O sistema já traz a regra **Lei Rouanet (IN MinC nº 29/2026)** preenchida e editável:
  - até 10% grátis para patrocinadores;
  - até 10% grátis para o proponente;
  - mínimo de 10% grátis social ou educativo;
  - mínimo de 20% com preço até R$ 50,00;
  - preço médio do inteiro até R$ 250,00;
  - estudantes com meia em no mínimo 40% dos vendidos;
  - valor por pessoa beneficiada até R$ 300,00;
  - ações formativas para 10% do público, de 20 a 500 pessoas;
  - prazo de prestação de contas de 60 dias e guarda dos documentos por 5 anos.
- Cada cota tem nome, tipo (gratuita ou com preço máximo), percentual mínimo ou máximo e base de cálculo (total de ingressos do plano). O administrador pode criar, renomear e inativar cotas.
- Uma cota pode permitir que a sobra vá para outra. Exemplo da Rouanet: sobras de patrocinador e proponente vão para social e popular.
- As obrigações de divulgação ficam na regra:
  - marcas obrigatórias, com as imagens e onde aparecem (página do evento, ingresso, e-mails);
  - texto padrão de crédito;
  - exigência de classificação indicativa em destaque.
- Os tipos de meia-entrada aceitos vêm do cadastro de tipos de entrada ([HU-171](../EP15-cadastros-da-administracao/HU-171-tipos-de-entrada-e-regras-de-meia-entrada.md)). A regra só indica o percentual mínimo de cada tipo, quando houver.
- Alterar uma regra não muda os eventos já vinculados. O evento guarda uma cópia dos valores na hora em que foi marcado como incentivado, e a alteração fica na auditoria.
- A tela mostra a norma de referência e o aviso "Confira os valores no texto oficial antes de usar".
