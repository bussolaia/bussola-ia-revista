# Bússola IA

Revista online de tecnologia em linguagem simples, hospedada no
**Cloudflare Pages (plano gratuito)**: https://bussolaia.pages.dev/

## Como funciona

- `data/articles.json` — fonte única das matérias (título, resumo, texto,
  fonte, imagem em `assets/img/`, editoria, tags, "o que fazer", glossário).
- `assets/style.css` e `assets/app.js` — visual e busca/filtro progressivos.
  A lista de matérias já vem no HTML: sem JavaScript, tudo continua visível.
- `build.py` — gera as páginas estáticas a partir do JSON:
  - `index.html` (capa pré-renderizada)
  - `materia/<slug>/index.html` (uma página por matéria, com Open Graph)
  - `editoria/<cat>/index.html` (só editorias que têm matéria)
  - `termos/index.html`, `sitemap.xml`, `robots.txt`

## Publicar matéria nova

1. Salve a imagem leve (WebP, até ~1200 px de largura) em `assets/img/`.
2. Adicione o objeto da matéria em `data/articles.json` (copie um existente;
   `cat` deve ser uma de: `ia`, `ciber`, `internet`, `ciencia`, `pro`, `games`).
   Toda editoria exibida no menu precisa ter pelo menos uma matéria real —
   nada de link vazio ou `href="#"`.
3. Rode o build:

   ```sh
   python3 build.py
   ```

4. Confira localmente e publique:

   ```sh
   python3 -m http.server 8000   # abra http://localhost:8000
   git add -A && git commit -m "Nova matéria: <título>" && git push
   ```

   O Cloudflare Pages publica automaticamente a partir do push.

## Regras da casa

- Fato sempre com fonte citada e data; nunca inventar fato, número ou declaração.
- Imagens leves e otimizadas, para caber no plano gratuito.
- Newsletter, Pix e PayPal ficam na capa e no rodapé das matérias.
