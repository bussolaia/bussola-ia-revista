#!/usr/bin/env python3
"""Build do Bússola IA (Cloudflare Pages, plano gratuito).

Lê data/articles.json e gera, sem dependências externas:
  - index.html                 (capa pré-renderizada, visível sem JavaScript)
  - materia/<slug>/index.html  (uma página por matéria, com Open Graph)
  - editoria/<cat>/index.html  (uma página por editoria com matéria)
  - termos/index.html
  - sitemap.xml e robots.txt

Uso:  python3 build.py
Para publicar matéria nova: adicione o objeto em data/articles.json
(imagem leve em assets/img/), rode o build e faça commit/push.
"""
import html
import json
import os
import re
import shutil

ROOT = os.path.dirname(os.path.abspath(__file__))
BASE = "https://bussolaia.pages.dev"
LOGO = "/assets/img/logo.webp"
FAVICON = "/assets/img/favicon.webp"

EDITORIAS = [
    ("ia", "Inteligência Artificial"),
    ("ciber", "Cibersegurança"),
    ("internet", "Internet"),
    ("ciencia", "Ciência e Espaço"),
    ("pro", "Pro / Negócios"),
    ("games", "Games e Consoles"),
]

# "Quem aparece nesta edição" (capa) — conteúdo preservado da edição nº 1.
VEJA_CARA = [
    ("/assets/img/ref-golpe-falso-advogado-whatsapp-0-92dbd9610c.webp", "", "Símbolo do WhatsApp — balão verde com telefone branco",
     "Aplicativo citado", "WhatsApp",
     "É o palco do golpe do falso advogado: perfis falsos com foto e nome verdadeiros pedem Pix por lá.",
     "Fonte: símbolo oficial do WhatsApp"),
    ("/assets/img/ref-cgu-regras-ia-governo-180-dias-0-42a1694020.webp", "", "Símbolo da CGU — Controladoria-Geral da União",
     "Órgão público", "CGU — Controladoria-Geral da União",
     "Publicou a portaria que cria regras obrigatórias para o uso de IA no órgão, com 180 dias de adaptação.",
     "Fonte: símbolo oficial da CGU"),
    ("/assets/img/ref-pl-2338-lei-ia-brasil-dezembro-0-ec8b782d6a.webp", "", "Símbolo da ANPD — Autoridade Nacional de Proteção de Dados",
     "Órgão público", "ANPD — Autoridade Nacional de Proteção de Dados",
     "É o órgão que o PL 2338, a futura lei brasileira de IA, aponta como fiscalizador dos sistemas de inteligência artificial.",
     "Fonte: símbolo oficial da ANPD"),
    ("/assets/img/ref-pl-2338-lei-ia-brasil-dezembro-1-b3a22b9771.webp", "cover", "Foto do Congresso Nacional, em Brasília, com as duas torres e as cúpulas do Senado e da Câmara",
     "Local citado", "Congresso Nacional — Brasília",
     "É onde o PL 2338/2023, o Marco Legal da IA, aguarda votação na Câmara dos Deputados ainda em dezembro.",
     "Fonte: foto do Congresso Nacional"),
    ("/assets/img/ref-ia-falhas-criptografia-3-fc459b05ff.webp", "", "Logotipo da OpenAI",
     "Empresa de IA citada", "OpenAI",
     "Na manchete, aparece ao lado da Nvidia defendendo a autorregulação do setor — enquanto a Microsoft pede limites em lei.",
     "Fonte: logotipo oficial da OpenAI"),
    (None, "cover", "Ilustração do Muse, o agente de IA da Meta, ajudando um estudante",  # imagem da matéria Muse
     "Inteligência artificial citada", "Muse — agente de IA da Meta",
     "O agente pessoal de IA tema de uma das matérias que seguem nesta edição.",
     "Fonte: ilustração da equipe Bússola IA"),
]


def esc(s):
    return html.escape(str(s or ""), quote=True)


def slug_of(a):
    return a.get("slug") or a["id"]


def url_of(a):
    return f"/materia/{slug_of(a)}/"


def cat_class(a):
    return "cat cat-alert" if a.get("catLabel") == "Golpes digitais" else "cat"


def refs_chips(a):
    refs = a.get("visualRefs") or []
    if not refs:
        return ""
    kinds = []
    for r in refs:
        if r["kind"] not in kinds:
            kinds.append(r["kind"])
    chips = "".join(
        f'<span class="ref-chip"><img src="{esc(r["img"])}" alt="{esc(r["alt"])}"'
        f'{" class=\"cover\"" if r.get("cover") else ""} loading="lazy"> '
        f'{esc(r["name"].split(" — ")[0].split(" (")[0])}</span>'
        for r in refs
    )
    return (f'<span class="home-refs"><span class="home-refs-label">👀 Veja de cara: '
            f'{esc(" · ".join(kinds))}</span><span class="ref-chips">{chips}</span></span>')


def card(a):
    busca = esc(f'{a["title"]} {a["dek"]} {" ".join(a.get("tags", []))} {a["catLabel"]}')
    return f'''<a class="card" href="{url_of(a)}" data-busca="{busca}" data-cat="{esc(a["cat"])}">
      <img src="{esc(a["img"])}" alt="{esc(a.get("alt", ""))}" loading="lazy">
      <div class="pad"><span class="{cat_class(a)}">{esc(a["catLabel"])}</span>
      <h3>{esc(a["title"])}</h3><p>{esc(a["dek"])}</p>{refs_chips(a)}
      <div class="meta">{esc(a["date"])} · {esc(a["read"])} de leitura</div></div></a>'''


def header(active_cat=None, manchete=""):
    nav = [f'<a href="/#ultimas"{" class=\"active\"" if active_cat == "todas" else ""}>Todas</a>']
    for cat, label in EDITORIAS:
        cls = ' class="active"' if active_cat == cat else ""
        nav.append(f'<a href="/editoria/{cat}/"{cls}>{label}</a>')
    nav += ['<a href="/#videos">Vídeos</a>', '<a href="/#especiais">Especiais</a>',
            '<a href="/#apoie">Apoie</a>']
    return f'''<div class="datebar"><div class="wrap">
  <span id="bussola-hoje">Quinta-feira, 10 de dezembro de 2026</span>
  <span><span id="bussola-hora">--:--</span> · Brasília &nbsp;|&nbsp; Edição nº 1{manchete}</span>
</div></div>
<header class="masthead"><div class="wrap">
  <a class="brand" href="/" aria-label="Bússola IA — página inicial">
    <img class="brand-logo" src="{LOGO}" width="52" height="52" alt="Logo Bússola IA — bússola azul e dourada com botão play amarelo">
    <span><span class="brand-name">BÚSSOLA <em>IA</em></span>
    <div class="brand-tag">Tecnologia explicada de forma simples — o futuro, traduzido para você</div></span>
  </a>
  <div class="mast-search" role="search">
    <input id="busca" type="search" placeholder="Busque por tema: criptografia, golpe, IA, bancos…" aria-label="Buscar na Bússola IA">
    <button class="btn btn-blue" id="busca-btn" type="button" aria-label="Buscar">🔍 Buscar</button>
  </div>
  <div class="mast-actions">
    <a class="btn btn-warm" href="/#apoie">Apoie a Bússola</a>
    <a class="btn btn-warm" href="/#newsletter">Receber novidades</a>
  </div>
  <button class="theme-toggle" id="theme-toggle" type="button" aria-pressed="false" aria-label="Ativar modo escuro"><span class="theme-icon" aria-hidden="true">🌙</span><span class="theme-label">Modo escuro</span></button>
</div></header>
<nav class="editorias" aria-label="Editorias"><div class="wrap">{''.join(nav)}</div></nav>'''


def footer():
    links = "".join(f'<a href="/editoria/{c}/">{label}</a>' for c, label in EDITORIAS)
    return f'''<footer><div class="wrap">
  <div class="foot-grid">
    <div><h4>Bússola IA</h4>
      <p style="font-size:.93rem;margin:0;max-width:36ch">Revista online de tecnologia da informação em linguagem didática. IA, cibersegurança, internet e ciência — com fontes verificadas e links para a matéria original em toda notícia.</p></div>
    <div><h4>Editorias</h4>{links}</div>
    <div><h4>Institucional</h4>
      <a href="/#apoie">Anuncie / Apoie</a>
      <a href="mailto:ney-2019@hotmail.com?subject=Fale%20conosco%20—%20B%C3%BAssola%20IA">Fale conosco</a>
      <a href="/#newsletter">Newsletter</a>
      <a href="/termos/">Termos de Uso e Privacidade</a></div>
  </div>
  <div class="foot-base"><span>© <span id="bussola-ano">2026</span> Bússola IA</span>
  <span>Mobile primeiro · Fonte grande · Sem paywall</span></div>
</div></footer>
<script src="/assets/app.js" defer></script>'''


def page(title, description, body, og_image=None, og_type="website", canonical="/"):
    og_img = og_image or LOGO
    if og_img.startswith("/"):
        og_img = BASE + og_img
    return f'''<!doctype html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="color-scheme" content="light dark">
<script>(function(){{try{{var t=localStorage.getItem('bussola-theme');if(t!=='dark'&&t!=='light'){{t=window.matchMedia&&window.matchMedia('(prefers-color-scheme: dark)').matches?'dark':'light';}}document.documentElement.setAttribute('data-theme',t);document.documentElement.style.colorScheme=t;}}catch(e){{document.documentElement.setAttribute('data-theme','light');}}}})();</script>
<noscript><style>.theme-toggle{{display:none}}</style></noscript>
<meta name="description" content="{esc(description)}">
<link rel="canonical" href="{BASE}{canonical}">
<link rel="icon" type="image/webp" href="{FAVICON}">
<link rel="apple-touch-icon" href="{LOGO}">
<meta property="og:type" content="{og_type}">
<meta property="og:site_name" content="Bússola IA">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(description)}">
<meta property="og:url" content="{BASE}{canonical}">
<meta property="og:image" content="{esc(og_img)}">
<meta name="twitter:card" content="summary_large_image">
<title>{esc(title)}</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800;900&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/assets/style.css">
<script type="application/ld+json">{{"@context":"https://schema.org","@type":"NewsMediaOrganization","name":"Bússola IA","description":"Revista online de tecnologia da informação em linguagem didática.","brand":"Bússola IA","url":"{BASE}/"}}</script>
</head>
<body>
{body}
</body>
</html>
'''


def support_html():
    return '''<div class="wrap"><div class="support" id="apoie">
    <h2>A Bússola é grátis para ler. <span>Quem apoia, ajuda a manter o rumo.</span></h2>
    <p>Todas as notícias são abertas, sem paywall. A receita do lançamento vem de três fontes, nesta ordem: apoio direto de leitores, um bloco de anúncio por matéria quando o tráfego justificar (Google AdSense) e a audiência do canal no YouTube, que leva leitores para cá — e daqui para lá.</p>
    <div class="sup-grid">
      <div class="sup-card"><h3>💙 Apoio por Pix</h3><p>Doe qualquer valor usando a chave Pix oficial da Bússola IA (e-mail):</p><p><code class="k" id="pix-key">neyrj34@gmail.com</code></p><p style="font-size:.85rem">Abra o app do seu banco, escolha Pix &gt; Pagar com chave e cole a chave acima. Confira o nome do recebedor antes de confirmar.</p><button class="btn btn-warm" id="copy-pix" type="button">Copiar chave Pix</button></div>
      <div class="sup-card"><h3>🌎 Apoio por PayPal</h3><p>Prefere PayPal (vale também para quem está fora do Brasil e quer apoiar em dólar)? Use o e-mail oficial da conta da Bússola IA:</p><p><code class="k" id="paypal-mail">ney-2019@hotmail.com</code></p><button class="btn btn-warm" id="copy-paypal" type="button">Copiar e-mail do PayPal</button></div>
      <div class="sup-card"><h3>📣 Apoio sem gastar nada</h3><p>Compartilhar uma matéria, se inscrever no canal e entrar na newsletter gratuita aumentam o alcance — e é o alcance que, depois, vira receita de anúncios.</p><a class="btn btn-warm" href="/#newsletter">Entrar na newsletter grátis</a></div>
    </div>
    <div class="ad-slot"><b>Publicidade</b>Espaço reservado — 1 bloco por matéria, bem marcado, ativado com o Google AdSense quando houver tráfego. Nada de redes de recomendação invasivas.</div>
  </div></div>'''


def newsletter_html():
    return '''<div class="newsletter" id="newsletter">
      <div><h2>A Bússola no seu e-mail, toda semana</h2>
      <p>Um resumo curto e didático das notícias de tecnologia que realmente importam. Grátis, sem spam — é o único cadastro do site.</p></div>
      <div><form class="nl-form" id="nl-form">
          <input id="nl-email" type="email" required placeholder="Insira seu e-mail" aria-label="Seu e-mail">
          <button class="btn btn-warm" type="submit">Quero receber</button></form>
        <div class="nl-note">Ao tocar em “Quero receber”, seu aplicativo de e-mail abre com o pedido de inscrição pronto para a redação.</div></div>
    </div>'''


def build_home(arts):
    lead = arts[0]
    side = [arts[1], arts[2], next(a for a in arts if a["id"] == "pl-2338-lei-ia-brasil-dezembro")]
    muse = next(a for a in arts if a["id"] == "muse")
    side_html = "".join(f'''<a class="side-card" href="{url_of(a)}">
          <img src="{esc(a["img"])}" alt="{esc(a.get("alt", ""))}" loading="lazy">
          <div><span class="{cat_class(a)}">{esc(a["catLabel"])}</span>
          <h3>{esc(a["title"])}</h3><p>{esc(a["dek"])}</p>
          <div class="meta">Bússola IA · {esc(a["date"])} · {esc(a["read"])} de leitura</div></div></a>''' for a in side)
    veja = ""
    for img, cls, alt, kind, name, desc, fonte in VEJA_CARA:
        src = img or muse["img"]
        veja += (f'<figure class="veja-card"><img{" class=\"cover\"" if cls else ""} src="{src}" alt="{esc(alt)}" loading="lazy">'
                 f'<span class="quem-kind">{esc(kind)}</span><strong>{esc(name)}</strong>'
                 f'<span class="desc">{esc(desc)}</span><small>{esc(fonte)}</small></figure>')
    cards = "\n".join(card(a) for a in arts)
    # Faixas por editoria: cabeçalho próprio + lista densa de manchetes.
    strips = ""
    for cat, label in EDITORIAS:
        items = [a for a in arts if a["cat"] == cat]
        if not items:
            continue
        lis = "".join(
            f'<li><a href="{url_of(a)}"><span class="ed-t">{esc(a["title"])}</span>'
            f'<span class="ed-m">{esc(a["date"])} · {esc(a["read"])} de leitura</span></a></li>'
            for a in items[:4])
        strips += f'''<section class="ed-strip" aria-label="Editoria {esc(label)}">
      <div class="ed-strip-head"><h3>{esc(label)}</h3><a href="/editoria/{cat}/">Ver a editoria →</a></div>
      <ul class="ed-list">{lis}</ul></section>'''
    body = f'''{header("todas", " — manchete: " + esc(lead["title"]))}
<main id="home">
  <div class="wrap hero">
    <div class="hero-grid">
      <a class="lead" href="{url_of(lead)}">
        <img src="{esc(lead["img"])}" alt="{esc(lead.get("alt", ""))}">
        <div class="lead-body">
          <span class="cat">{esc(lead["catLabel"])} · Manchete</span>
          <h1>{esc(lead["title"])}</h1>
          <p>{esc(lead["dek"])}</p>
          <div class="meta">Por Bússola IA · {esc(lead["date"])} · {esc(lead["read"])} de leitura</div>
        </div>
      </a>
      <div class="side-stack">
        <h2 class="side-title">Também em destaque</h2>
        {side_html}
      </div>
    </div>

    <section class="veja-cara" aria-label="Quem aparece nesta edição">
      <h2>👀 Quem aparece nesta edição — veja de cara</h2>
      <p>Sem precisar abrir matéria nenhuma: quando a notícia fala de uma agência, de uma marca, de uma inteligência artificial ou de um lugar, a imagem dele está aqui — foto, símbolo ou logotipo, com o nome e o que ele é. É a comunicação visual da edição, logo na capa.</p>
      <div class="veja-grid">{veja}</div>
      <p style="margin:14px 0 0;font-size:.85rem;color:var(--ink2)">A voz da manchete é Brad Smith, presidente da Microsoft — nesta edição ele entra pelo nome e pelo cargo, sem foto inventada. Quando houver uma foto oficial disponível de uma pessoa citada, ela entra aqui e no começo da matéria, do mesmo jeito. Dentro de cada matéria, a mesma faixa aparece logo após o título, em “Quem aparece nesta matéria”.</p>
    </section>

    {newsletter_html()}
  </div>

  <section class="bloco" id="ultimas"><div class="wrap">
    <div class="sec-head"><h2>Últimas <span>notícias</span></h2><p>Em linguagem simples: o que aconteceu, por que importa e o que fazer</p></div>
    <div class="grid" id="grid-cards">
{cards}
    </div>
    <div class="empty" id="empty-search">Nenhuma matéria encontrada para essa busca. Tente outra palavra, como “IA”, “golpe” ou “banco”.</div>
    <div class="empty" id="empty-cat">Ainda não há matérias nesta editoria. Volte em breve.</div>
    {strips}
  </div></section>

  <div class="video-band" id="videos"><div class="wrap">
    <section class="bloco">
      <div class="sec-head"><h2>Bússola IA no <span>YouTube</span></h2><p>O site e o canal se completam: aqui você lê, lá você assiste</p></div>
      <div class="video-grid">
        <div class="video-frame">
          <img src="{esc(lead["img"])}" alt="Capa ilustrada do tema do vídeo sobre criptografia pós-quântica" loading="lazy">
          <a class="play" href="https://www.youtube.com/channel/UCGFe_Mwlb1aQyDZCAlw6big" target="_blank" rel="noopener"><i>▶</i> Assistir no canal Bússola IA</a>
        </div>
        <div>
          <h3 style="font-size:1.5rem;margin:0 0 10px">Documentários curtos sobre IA, tecnologia e cibersegurança</h3>
          <p>O canal Bússola IA publica análises aprofundadas, com fontes verificadas, no mesmo espírito desta revista: nada de pânico, nada de promessa milagrosa — só o que aconteceu, explicado. O canal também aprofunda temas desta edição, como o debate sobre os limites da inteligência artificial — da fala do presidente da Microsoft à corrida para votar a lei brasileira de IA.</p>
          <p><strong>Novo vídeo no canal:</strong> <a href="https://youtu.be/lD0l_zo4_sU" target="_blank" rel="noopener"><strong>“Muse: o que é a IA que trabalha para você 24 horas?”</strong></a> — vídeo público de 8:15, publicado em 5 dez 2026, sobre o <strong>Muse, o agente pessoal de IA da Meta</strong>: o que ele é, o que ele faz e o que ele não faz sem autorização. A matéria completa está nesta edição.</p>
          <p style="display:flex;gap:10px;flex-wrap:wrap"><a class="btn btn-blue" href="https://youtu.be/lD0l_zo4_sU" target="_blank" rel="noopener">▶ Assistir ao vídeo do Muse (8:15)</a>
          <a class="btn btn-outline" href="{url_of(muse)}">Ler a matéria sobre o Muse</a>
          <a class="btn btn-dark" href="https://www.youtube.com/channel/UCGFe_Mwlb1aQyDZCAlw6big" target="_blank" rel="noopener">Ir para o canal →</a></p>
        </div>
      </div>
    </section>
  </div></div>

  <section class="bloco" id="especiais"><div class="wrap">
    <div class="sec-head"><h2>Entenda em <span>1 minuto</span></h2><p>Especiais didáticos: os termos que aparecem nas notícias, sem complicação</p></div>
    <div class="gloss">
      <article><h3>O que é criptografia pós-quântica?</h3><p>É um novo tipo de “cadeado digital” feito para resistir a computadores quânticos, que no futuro poderão abrir os cadeados atuais. “Pós-quântica” não é um computador: é a fechadura nova, criada antes de a chave-mestra existir.</p></article>
      <article><h3>O que é phishing?</h3><p>É a “pescaria” de dados: o golpista joga uma mensagem falsa (multa, prêmio, problema no banco) como isca e espera você clicar, baixar um arquivo ou digitar sua senha. Com IA, a isca agora vem em português perfeito e com a sua cara.</p></article>
      <article><h3>O que é um agente de IA?</h3><p>Diferente do chatbot, que só conversa, o agente executa tarefas: pesquisa, compra, paga e decide dentro de limites que alguém configurou. A pergunta-chave de 2026 é simples: quem configurou os limites — e quem desliga se der errado? Um exemplo é o Muse, o agente pessoal da Meta — tema de uma das matérias desta revista.</p></article>
    </div>
  </div></section>

  {support_html()}
</main>
{footer()}'''
    return page("Bússola IA — Revista de Tecnologia explicada de forma simples",
                "Bússola IA — revista online de tecnologia da informação em linguagem simples e didática: inteligência artificial, cibersegurança, internet e ciência, com fontes verificadas.",
                body, og_image=lead["img"], canonical="/")


def quem_html(a):
    refs = a.get("visualRefs") or []
    if not refs:
        return ""
    cards = "".join(
        f'<figure class="quem-card"><img{" class=\"cover\"" if r.get("cover") else ""} src="{esc(r["img"])}" alt="{esc(r["alt"])}" loading="lazy">'
        f'<span class="quem-kind">{esc(r["kind"])}</span><h3>{esc(r["name"])}</h3><p>{esc(r["caption"])}</p>'
        f'<p class="quem-fonte">Fonte da imagem: {esc(r["fonte"])}</p></figure>' for r in refs)
    return f'''<section class="quem" aria-label="Quem aparece nesta matéria">
      <h2>👀 Quem aparece nesta matéria — veja de cara</h2>
      <p class="quem-sub">Antes de ler, reconheça quem é quem: a agência, a marca, a IA e o local citados no texto, com a imagem de cada um.</p>
      <div class="quem-grid">{cards}</div></section>'''


def build_article(a, arts):
    rel = [x for x in arts if x["id"] != a["id"] and
           (x["cat"] == a["cat"] or set(x.get("tags", [])) & set(a.get("tags", [])))][:3]
    if len(rel) < 3:
        rel += [x for x in arts if x["id"] != a["id"] and x not in rel][:3 - len(rel)]
    fazer = "".join(f"<li>{esc(f)}</li>" for f in a.get("fazer", []))
    tags = "".join(f'<span class="tag">{esc(t)}</span>' for t in a.get("tags", []))
    leia = "".join(f'<a href="{url_of(r)}"><span class="{cat_class(r)}">{esc(r["catLabel"])}</span>'
                   f'<h4>{esc(r["title"])}</h4></a>' for r in rel)
    desc = re.sub(r"\s+", " ", a["dek"])[:300]
    body = f'''{header(a["cat"])}
<main class="reader wrap">
  <a class="backlink" href="/">← Voltar para a capa</a>
  <span class="{cat_class(a)}">{esc(a["catLabel"])}</span>
  <h1>{esc(a["title"])}</h1>
  <p class="dek">{esc(a["dek"])}</p>
  <div class="meta">Por <strong>{esc(a["author"])}</strong> · {esc(a["date"])} · {esc(a["read"])} de leitura · bussola-ia / {esc(a["cat"])} / 2026-12 / {esc(a["id"])}</div>
  <div class="reader-hero"><img src="{esc(a["img"])}" alt="{esc(a.get("alt", ""))}"></div>
  {quem_html(a)}
  <div class="article-body">{a["body"]}
    <div class="didatico"><h3>✅ O que fazer agora</h3><ul>{fazer}</ul></div>
    <p><em>{esc(a["gloss"])}</em></p>
    <p style="font-size:.95rem">Fonte: <a href="{esc(a["sourceUrl"])}" target="_blank" rel="noopener">{esc(a["sourceName"])}</a> · Ilustração: equipe Bússola IA</p>
  </div>
  <div class="tags">{tags}</div>
  <div class="ad-slot"><b>Publicidade</b>Espaço reservado para o Google AdSense — 1 bloco por matéria, ativado quando houver tráfego.</div>
  <h3 style="font-size:1.3rem">Leia também</h3>
  <div class="leia">{leia}</div>
  {newsletter_html()}
</main>
{footer()}'''
    return page(f'{a["title"]} | Bússola IA', desc, body, og_image=a["img"],
                og_type="article", canonical=url_of(a))


def build_editoria(cat, label, arts):
    items = [a for a in arts if a["cat"] == cat]
    if items:
        listing = '<div class="grid">' + "\n".join(card(a) for a in items) + "</div>"
    else:
        listing = '<div class="empty" style="display:block">Ainda não há matérias nesta editoria. Volte em breve.</div>'
    body = f'''{header(cat)}
<main>
  <section class="bloco"><div class="wrap">
    <div class="sec-head"><h2>{esc(label)}</h2><p>Matérias da editoria {esc(label)}, em linguagem simples e com fonte citada</p></div>
    {listing}
    <div class="empty" id="empty-search">Nenhuma matéria encontrada para essa busca. Tente outra palavra, como “IA”, “golpe” ou “banco”.</div>
    <p style="margin-top:22px"><a class="backlink" href="/">← Voltar para a capa</a></p>
  </div></section>
  <div class="wrap">{newsletter_html()}</div>
</main>
{footer()}'''
    return page(f"{label} | Bússola IA",
                f"Matérias de {label} da Bússola IA, revista de tecnologia em linguagem simples, com fontes verificadas.",
                body, canonical=f"/editoria/{cat}/")


def build_terms():
    body = f'''{header()}
<main class="reader wrap">
  <a class="backlink" href="/">← Voltar para a capa</a>
  <h1>Termos de Uso e Privacidade</h1>
  <div class="article-body">
    <p><strong>Uso:</strong> o conteúdo da Bússola IA é informativo e educacional, publicado com links para as fontes originais em cada matéria. Você pode compartilhar os links livremente; a republicação de textos completos pede autorização da redação.</p>
    <p><strong>Privacidade:</strong> esta edição de lançamento não usa cookies de rastreamento nem coleta dados de leitura. O único cadastro é a newsletter gratuita: ao se inscrever, seu e-mail é usado apenas para enviar o resumo semanal, e você pode cancelar quando quiser respondendo a qualquer edição. Doações por Pix ou PayPal são processadas pelas instituições de pagamento — a Bússola IA não recebe nem guarda dados do seu cartão ou da sua conta.</p>
    <p><strong>Publicidade:</strong> quando ativada, será limitada a um bloco por matéria, sempre identificado com o selo “Publicidade”.</p>
  </div>
</main>
{footer()}'''
    return page("Termos de Uso e Privacidade | Bússola IA",
                "Termos de uso e privacidade da Bússola IA: conteúdo informativo, sem cookies de rastreamento, newsletter gratuita e publicidade identificada.",
                body, canonical="/termos/")


def write(path, content):
    full = os.path.join(ROOT, path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, "w", encoding="utf-8") as f:
        f.write(content)
    return full


def main():
    with open(os.path.join(ROOT, "data", "articles.json"), encoding="utf-8") as f:
        arts = json.load(f)

    # Limpa páginas geradas antigas (matérias/editorias removidas não ficam no ar).
    for d in ("materia", "editoria", "termos"):
        shutil.rmtree(os.path.join(ROOT, d), ignore_errors=True)

    write("index.html", build_home(arts))
    for a in arts:
        write(f"materia/{slug_of(a)}/index.html", build_article(a, arts))
    cats_with = []
    for cat, label in EDITORIAS:
        if any(a["cat"] == cat for a in arts):
            cats_with.append(cat)
            write(f"editoria/{cat}/index.html", build_editoria(cat, label, arts))
    write("termos/index.html", build_terms())

    urls = ["/"] + [url_of(a) for a in arts] + [f"/editoria/{c}/" for c in cats_with] + ["/termos/"]
    sitemap = ('<?xml version="1.0" encoding="UTF-8"?>\n'
               '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' +
               "".join(f"  <url><loc>{BASE}{u}</loc></url>\n" for u in urls) +
               "</urlset>\n")
    write("sitemap.xml", sitemap)
    write("robots.txt", f"User-agent: *\nAllow: /\n\nSitemap: {BASE}/sitemap.xml\n")
    print(f"OK: home + {len(arts)} matérias + {len(cats_with)} editorias + termos + sitemap ({len(urls)} URLs)")


if __name__ == "__main__":
    main()
