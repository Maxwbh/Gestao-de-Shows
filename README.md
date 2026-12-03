# Gestão de Shows

Sistema de gestão e venda de ingressos para shows e eventos.

Referências de produto:

- **Sympla** (https://www.sympla.com.br/) — experiência do comprador, vitrine, lotes, cupons, check-in por app e repasse financeiro ao produtor.
- **Odoo 20 — módulo Eventos** — gestão interna do evento: estágios, tipos de ingresso, perguntas de inscrição, comunicações agendadas, crachás, combos de ingresso.

## Documentação de planejamento

| Documento | Conteúdo |
|---|---|
| [docs/planejamento/visao-do-produto.md](docs/planejamento/visao-do-produto.md) | Visão, personas, escopo e glossário |
| [docs/planejamento/historias-de-usuario.md](docs/planejamento/historias-de-usuario.md) | Épicos e Histórias de Usuário (HU) com critérios de aceite |
| [docs/planejamento/roadmap.md](docs/planejamento/roadmap.md) | Priorização (MoSCoW) e releases sugeridas |
| [docs/planejamento/fluxo-de-telas.md](docs/planejamento/fluxo-de-telas.md) | Fluxo de telas e wireframes da criação de evento, do mapa do local, de cupom, da compra e dos kits (com lacunas a decidir) |
| [docs/planejamento/revisao-mvp.md](docs/planejamento/revisao-mvp.md) | Revisão das HUs e do processo, prioridades, arquitetura proposta e identidade M&S do Brasil |
| [docs/planejamento/arquitetura.md](docs/planejamento/arquitetura.md) | Arquitetura: produto em Django primeiro, migração para Oracle APEX depois; pagamentos pela Cobranca-API |
| [docs/planejamento/revisao-hus-prototipo.md](docs/planejamento/revisao-hus-prototipo.md) | Revisão das HUs contra o protótipo; fluxos do administrador e do comprador revisados |
| [docs/planejamento/administracao.md](docs/planejamento/administracao.md) | Fluxos administrativos, cadastros e matriz de cobertura do protótipo |
| [docs/planejamento/estimativa.md](docs/planejamento/estimativa.md) | Estimativa de esforço do MVP em Django, APEX e Odoo, e do plano Django → APEX |
| [prototipo/](prototipo/) | Fonte do protótipo navegável, com a identidade M&S do Brasil |
| [marca/](marca/) | Kit de marca M&S do Brasil v0.7 (aprovado em 03/12/2026): assinaturas, favicon, tokens e manual |

---

<p>
  <sub>Gestão de Shows · um projeto</sub><br>
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="marca/svg/ms-assinatura-horizontal-fundo-escuro.svg">
    <img src="marca/svg/ms-assinatura-horizontal-fundo-claro.svg" alt="M&amp;S do Brasil" height="28">
  </picture>
</p>

<sub>A marca M&S do Brasil não está coberta pela licença do código; veja [marca/TERMOS-DE-USO.md](marca/TERMOS-DE-USO.md).</sub>
