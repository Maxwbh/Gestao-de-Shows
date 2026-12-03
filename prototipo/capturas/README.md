# Capturas das telas

Gera as imagens de `docs/assets/telas/`, usadas nas HUs, a partir dos quadros `*.dc.html`.

- `runtime.js`: renderizador mínimo dos quadros (`{{ }}`, `sc-for`, `sc-if`, `onClick`, `setState`).
- `telas.json`: uma linha por tela, com `[quadro, código, cliques, {"state": ...}]`. O `state` abre a aba, o painel ou o modal da tela. Com `"fit": true`, a imagem fica com a altura do conteúdo, e não com a altura do quadro no canvas.
- `capturar.js`: abre cada quadro no Chromium (Playwright) e salva o PNG de 1280 px de largura.
- `otimizar.py`: reduz para 256 cores e grava em `docs/assets/telas/`.

Os comandos abaixo rodam a partir da raiz do repositório.

```bash
node prototipo/capturas/capturar.js prototipo/capturas/telas.json /tmp/telas
```

```bash
python3 prototipo/capturas/otimizar.py /tmp/telas docs/assets/telas
```

Para a demonstração da administração (`administracao.html`, 27 telas e o formulário de novo cadastro), as imagens ficam em `docs/assets/telas/adm/`:

```bash
node prototipo/capturas/capturar-administracao.js /tmp/telas-adm
```

```bash
python3 prototipo/capturas/otimizar.py /tmp/telas-adm docs/assets/telas/adm
```

As fontes Inter e JetBrains Mono precisam estar instaladas na máquina; sem elas, o navegador usa a fonte padrão.
