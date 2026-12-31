# Publicação desta versão

Roteiro para levar a versão do PR para o ar. **Publicar em produção depende de autorização à parte**; este roteiro só deixa tudo pronto. Use a homologação antes ([roteiro](homologacao.md)) e o [deploy](../../deploy/README.md) para os comandos do servidor.

## O que já foi conferido (28/12/2026)

| Conferência | Resultado |
|---|---|
| Testes automáticos (821) e CI do PR (`testes` e `producao`) | Ok |
| `check --deploy` com as configurações de produção | Ok |
| Migrações sobre uma base da versão atual (`planejamento`) com dados fictícios | Ok, sem erro |
| Volta das migrações (versão anterior) | Ok, sem erro |
| `revisar_equipe` antes e depois de `--aplicar` | Ok, lista o que muda |
| Variáveis novas no `.env` | Nenhuma |

## Migrações desta versão

Todas rodam no `deploy.sh`, depois do backup.

| Migração | O que faz | Volta |
|---|---|---|
| `comunicacao 0011` | Troca o texto padrão do e-mail da equipe (convite → link para criar a senha). Texto editado pela produtora fica. | Sem desfazer o texto |
| `contas 0004` | Vários perfis por pessoa. Copia o perfil antigo para a lista de perfis e os vínculos de Portaria e Bilheteria para permissões por espetáculo. | Sim |
| `incentivo 0004` | Rascunho e versão da regra de incentivo. | Sim |
| `pedidos 0007` e `0008` | Cupom por ingresso e "sem cupom" no carrinho e no pedido. | Sim |
| `pedidos 0009` | Regras da compra congeladas no pedido (B7). Pedidos antigos recebem as Regras de venda de hoje, que já valiam para eles. | Sem desfazer os dados |

## Passo a passo

1. **Autorização** para publicar em produção, com data e janela combinadas (fora de venda forte e de dia de evento).
2. **Homologação:** publicar o PR no ambiente de homologação e passar os casos do [roteiro](homologacao.md). Problema encontrado vira correção com teste antes de seguir.
3. **Juntar o PR** na `planejamento` e depois na `main`, como de costume.
4. **Publicar:** no servidor, `deploy.sh main`. O script faz backup, roda `check --deploy`, aplica as migrações, mostra o relatório do `revisar_equipe` e só troca a versão quando o `/saude/` responde.
5. **Revisar a equipe:** ler o relatório com o Administrador. Quem aparecer "sem espetáculo válido na Portaria" ou na Bilheteria precisa de um espetáculo liberado em Configurações › Usuários. Convites pendentes antigos são encerrados: cadastre a pessoa em Novo usuário. Com o relatório aprovado:

   ```bash
   docker compose run --rm web python manage.py revisar_equipe --aplicar
   ```

6. **Conferir no ar** (10 min):
   - entrar como Administrador e abrir Configurações › Usuários: perfis e espetáculos de cada pessoa como antes;
   - abrir um pedido antigo: prazo de arrependimento e de correção iguais aos de antes;
   - um operador da Portaria abre o Check-in do evento liberado;
   - Sentry sem erro novo na primeira hora.

## Se der errado

- Erro antes da troca de versão: o `deploy.sh` para e a versão anterior continua no ar.
- Erro depois: voltar `VERSAO` no `.env` e o **backup feito pelo `deploy.sh`** antes das migrações ([deploy, seção Voltar](../../deploy/README.md#voltar-à-versão-anterior)). Pedidos feitos depois da publicação ficam fora desse backup: anote-os antes de restaurar.
