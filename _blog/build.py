"""Publica o blog da Incanto.

Lê _blog/posts/*.json e gera, só para os posts cuja data já chegou (horário de Brasília):
  blog/<slug>/index.html, blog/index.html, blog/feed.json (usado pela home),
  blog/rss.xml e sitemap.xml.
Roda todo dia pela rotina "Publicar blog" do GitHub. Sem dependências externas.
"""
import json, os, glob, shutil, html, urllib.parse as up
from datetime import datetime, timezone, timedelta

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
SITE = 'https://incantopasticceria.com.br/'
WAN = '5562992747751'
BR = timezone(timedelta(hours=-3))
MES = ['janeiro', 'fevereiro', 'março', 'abril', 'maio', 'junho', 'julho', 'agosto', 'setembro', 'outubro', 'novembro', 'dezembro']


def wa(t): return 'https://wa.me/' + WAN + '?text=' + up.quote(t)
def esc(t): return html.escape(t, quote=True)
def data_br(d): return f"{d.day} de {MES[d.month - 1]} de {d.year}"


CSS = """:root{--bk:#0A0A0A;--iv:#FAF8F4;--gold:#C9A24B;--gold2:#E2C47A;--mut:#CFC8BC;--mut2:#9A9388;--line:rgba(201,162,75,.22);--serif:'Cormorant Garamond','Times New Roman',serif;--sans:'Poppins','Helvetica Neue',Arial,sans-serif;color-scheme:dark}
*{box-sizing:border-box}body{margin:0;background:var(--bk);color:var(--iv);font-family:var(--sans);-webkit-font-smoothing:antialiased}img{display:block;max-width:100%;height:auto}a{color:var(--gold);text-decoration:none}a:hover{color:var(--gold2)}
.k{font:500 11px/1.4 var(--sans);letter-spacing:.3em;text-transform:uppercase;margin:0}.wrap{max-width:1180px;margin:0 auto;padding-inline:max(20px,4vw)}
.hd{position:sticky;top:0;z-index:20;background:rgba(10,10,10,.92);backdrop-filter:blur(12px);-webkit-backdrop-filter:blur(12px);border-bottom:1px solid rgba(201,162,75,.16)}.hd .wrap{display:flex;justify-content:space-between;align-items:center;height:76px;gap:16px}.hd img{height:28px;width:auto}
.btn{display:inline-flex;align-items:center;justify-content:center;min-height:48px;padding:0 24px;border:1px solid var(--gold);color:var(--iv);font:500 11px/1 var(--sans);letter-spacing:.26em;text-transform:uppercase;transition:background .4s,color .4s}.btn:hover,.btn.f{background:var(--gold);color:var(--bk)}.btn.f:hover{background:var(--gold2)}
h1{margin:0;font:400 clamp(42px,6vw,84px)/1.03 var(--serif);letter-spacing:-.015em;text-wrap:balance}
.lead{margin:0;font:400 italic clamp(22px,2.2vw,28px)/1.45 var(--serif);color:var(--gold2);max-width:34em}
.meta{display:flex;gap:16px;flex-wrap:wrap;color:var(--mut2)}
.art{max-width:720px;margin:0 auto;padding-inline:max(20px,4vw)}.art h2{margin:56px 0 16px;font:400 clamp(30px,3.4vw,42px)/1.1 var(--serif)}.art p,.art li{font:300 18px/1.85 var(--sans);color:var(--mut)}.art p{margin:0 0 20px}.art strong{color:var(--iv);font-weight:500}.art ol,.art ul{padding-left:22px;margin:0 0 20px}.art li{margin-bottom:8px}
.art table{width:100%;border-collapse:collapse;margin:8px 0 24px;font:300 16px/1.5 var(--sans)}.art th,.art td{text-align:left;padding:12px 8px;border-bottom:1px solid var(--line)}.art th{font:500 11px/1.4 var(--sans);letter-spacing:.22em;text-transform:uppercase;color:var(--gold)}
.cover{aspect-ratio:16/9;overflow:hidden;margin:48px 0}.cover img{width:100%;height:100%;object-fit:cover}
.cta{margin:64px 0 0;padding:32px;border:1px solid rgba(201,162,75,.35);display:flex;flex-direction:column;gap:18px}.cta p{margin:0;font:400 italic 28px/1.3 var(--serif);color:var(--iv)}
.more{margin-top:96px;display:flex;flex-direction:column;gap:28px}.grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:40px 32px}.post{display:flex;flex-direction:column;gap:16px;color:var(--iv)}.post .ph{aspect-ratio:16/11;overflow:hidden}.post img{width:100%;height:100%;object-fit:cover;transition:transform 1.2s}.post:hover img{transform:scale(1.05)}.post h2,.post h3{margin:0;font:400 clamp(28px,3vw,40px)/1.1 var(--serif);text-wrap:balance}.post:hover h2,.post:hover h3{color:var(--gold2)}.post p{margin:0;font:300 16px/1.7 var(--sans);color:var(--mut)}
.ft{border-top:1px solid rgba(255,255,255,.06);margin-top:120px;padding-block:28px;color:#A39C90}
@media (max-width:760px){.grid{grid-template-columns:minmax(0,1fr)}.art p,.art li{font-size:17px}}"""

ICONS = '<link rel="icon" href="/favicon.ico" sizes="any"><link rel="icon" type="image/png" sizes="32x32" href="/favicon-32.png"><link rel="apple-touch-icon" href="/apple-touch-icon.png"><link rel="manifest" href="/site.webmanifest">'
FONTS = '<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,400;0,500;1,400;1,500&family=Poppins:wght@300;400;500&display=swap">'
ORG = {"@type": "Organization", "name": "Incanto Pasticceria", "url": SITE, "logo": {"@type": "ImageObject", "url": SITE + "img/logo.png"}}


def page(title, desc, path, body, img, ld, og_type='website', extra=''):
    url = SITE + path
    return f'''<!doctype html><html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments);}}(function(){{var c=null;try{{c=localStorage.getItem('incanto_consent');}}catch(e){{}}var g=c==='all'?'granted':'denied';gtag('consent','default',{{ad_storage:g,ad_user_data:g,ad_personalization:g,analytics_storage:g,functionality_storage:'granted',security_storage:'granted',wait_for_update:500}});window.__incantoConsent=c;}})();</script><script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments);}}(function(w,d,s,l,i){{w[l]=w[l]||[];w[l].push({{'gtm.start':new Date().getTime(),event:'gtm.js'}});var f=d.getElementsByTagName(s)[0],j=d.createElement(s),dl=l!='dataLayer'?'&l='+l:'';j.async=true;j.src='https://www.googletagmanager.com/gtm.js?id='+i+dl;f.parentNode.insertBefore(j,f);}})(window,document,'script','dataLayer','GTM-W65RJ636');</script><script>!function(f,b,e,v,n,t,s){{if(f.fbq)return;n=f.fbq=function(){{n.callMethod?n.callMethod.apply(n,arguments):n.queue.push(arguments)}};if(!f._fbq)f._fbq=n;n.push=n;n.loaded=!0;n.version='2.0';n.queue=[];t=b.createElement(e);t.async=!0;t.src=v;s=b.getElementsByTagName(e)[0];s.parentNode.insertBefore(t,s)}}(window,document,'script','https://connect.facebook.net/en_US/fbevents.js');fbq('consent',window.__incantoConsent==='all'?'grant':'revoke');fbq('init','1676808004245034');fbq('track','PageView');</script>
<title>{esc(title)}</title><meta name="description" content="{esc(desc)}"><link rel="canonical" href="{url}"><meta name="robots" content="index,follow,max-image-preview:large"><meta name="theme-color" content="#0A0A0A">
<meta property="og:type" content="{og_type}"><meta property="og:site_name" content="Incanto Pasticceria"><meta property="og:locale" content="pt_BR"><meta property="og:title" content="{esc(title)}"><meta property="og:description" content="{esc(desc)}"><meta property="og:image" content="{SITE}{img}"><meta property="og:url" content="{url}"><meta name="twitter:card" content="summary_large_image">{extra}
<link rel="alternate" type="application/rss+xml" title="Blog Incanto" href="{SITE}blog/rss.xml">
{ICONS}{FONTS}<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
<style>{CSS}</style></head><body><noscript><iframe src="https://www.googletagmanager.com/ns.html?id=GTM-W65RJ636" height="0" width="0" style="display:none;visibility:hidden"></iframe></noscript><noscript><img height="1" width="1" style="display:none" alt="" src="https://www.facebook.com/tr?id=1676808004245034&amp;ev=PageView&amp;noscript=1"></noscript>
<header class="hd"><div class="wrap"><a href="/" aria-label="Incanto Pasticceria, início"><img src="/img/logo.png" alt="Incanto Pasticceria" width="101" height="28"></a><nav style="display:flex;gap:10px;align-items:center" aria-label="Principal"><a class="k" href="/blog/" style="color:#E6E0D5;padding:12px">Blog</a><a class="btn" href="/#monte">Encomendar</a></nav></div></header>
<main>{body}</main>
<footer class="ft"><div class="wrap k" style="font-size:10px;display:flex;justify-content:space-between;gap:16px;flex-wrap:wrap"><span>© Incanto Pasticceria · Confeitaria artesanal em Anápolis · GO</span><span style="display:flex;gap:18px;flex-wrap:wrap"><a href="/privacidade/">Privacidade e cookies</a><a href="#" data-cookies>Preferências de cookies</a><a href="https://www.instagram.com/pasticceriaincanto/" target="_blank" rel="noopener">@pasticceriaincanto</a></span></div></footer><script src="/cookies.js" defer></script>
</body></html>'''


def card(p, tag='h2'):
    return f'<a class="post" href="/blog/{p["slug"]}/"><div class="ph"><img src="/{p["img"]}" alt="{esc(p["title"])}" loading="lazy" width="1200" height="825"></div><p class="k" style="color:var(--gold)">{p["cat"]}</p><{tag}>{p["title"]}</{tag}><p>{esc(p["desc"])}</p></a>'


def main():
    agora = datetime.fromisoformat(os.environ['BLOG_AGORA']) if os.environ.get('BLOG_AGORA') else datetime.now(BR)
    todos = [json.load(open(f)) for f in sorted(glob.glob(os.path.join(RAIZ, '_blog', 'posts', '*.json')))]
    for p in todos:
        p['_d'] = datetime.fromisoformat(p['date'])
    pub = sorted([p for p in todos if p['_d'] <= agora], key=lambda p: p['_d'], reverse=True)
    vivos = {p['slug'] for p in pub}
    bdir = os.path.join(RAIZ, 'blog')
    os.makedirs(bdir, exist_ok=True)
    for d in os.listdir(bdir):
        if os.path.isdir(os.path.join(bdir, d)) and d not in vivos:
            shutil.rmtree(os.path.join(bdir, d))

    for p in pub:
        href = p.get('ctahref') or wa(p['ctat'])
        tgt = '' if p.get('ctahref') else ' target="_blank" rel="noopener"'
        outros = [q for q in pub if q['slug'] != p['slug']][:2]
        mais = f'<section class="more wrap" style="max-width:1180px" aria-label="Leia também"><p class="k" style="color:var(--gold)">Leia também</p><div class="grid">{"".join(card(q, "h3") for q in outros)}</div></section>' if outros else ''
        body = f'''<article><div class="wrap" style="padding-top:clamp(56px,8vw,110px);display:flex;flex-direction:column;gap:24px;max-width:960px">
<nav class="k" aria-label="Você está em" style="color:var(--mut2)"><a href="/" style="color:var(--mut2)">Início</a> · <a href="/blog/" style="color:var(--mut2)">Blog</a></nav>
<p class="k" style="color:var(--gold)">{p["cat"]}</p><h1>{p["title"]}</h1><p class="lead">{p["lead"]}</p>
<p class="k meta" style="font-size:10px"><time datetime="{p["date"]}">{data_br(p["_d"])}</time><span>Por Incanto Pasticceria</span></p></div>
<div class="wrap" style="max-width:960px"><div class="cover"><img src="/{p["img"]}" alt="{esc(p["title"])}" width="1200" height="675" fetchpriority="high"></div></div>
<div class="art">{p["html"]}
<div class="cta"><p>{p["cta"]}</p><div style="display:flex;gap:12px;flex-wrap:wrap"><a class="btn f" href="{href}"{tgt}>{p["ctab"]}</a><a class="btn" href="/#catalogo">Ver o catálogo</a></div></div></div></article>{mais}'''
        ld = [{"@context": "https://schema.org", "@type": "BlogPosting", "headline": p['title'], "description": p['desc'], "image": [SITE + p['img']],
               "datePublished": p['date'], "dateModified": p.get('updated', p['date']), "inLanguage": "pt-BR", "articleSection": p['cat'],
               "mainEntityOfPage": SITE + f"blog/{p['slug']}/", "author": ORG, "publisher": ORG},
              {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
                  {"@type": "ListItem", "position": 1, "name": "Início", "item": SITE},
                  {"@type": "ListItem", "position": 2, "name": "Blog", "item": SITE + "blog/"},
                  {"@type": "ListItem", "position": 3, "name": p['title'], "item": SITE + f"blog/{p['slug']}/"}]}]
        extra = f'<meta property="article:published_time" content="{p["date"]}"><meta property="article:section" content="{p["cat"]}">'
        d = os.path.join(bdir, p['slug'])
        os.makedirs(d, exist_ok=True)
        open(os.path.join(d, 'index.html'), 'w').write(page(p['title'] + ' · Blog Incanto', p['desc'], f"blog/{p['slug']}/", body, p['img'], ld, 'article', extra))

    body = f'''<div class="wrap" style="padding-top:clamp(56px,8vw,110px);display:flex;flex-direction:column;gap:56px">
<div style="display:flex;flex-direction:column;gap:20px"><p class="k" style="color:var(--gold)">Blog Incanto</p><h1>Histórias que dão água na boca.</h1><p class="lead">Receitas, novidades, tendências e a história dos doces, direto da nossa cozinha em Anápolis.</p></div>
<div class="grid">{"".join(card(p) for p in pub)}</div></div>'''
    ld = {"@context": "https://schema.org", "@type": "Blog", "name": "Blog Incanto", "url": SITE + "blog/", "inLanguage": "pt-BR", "publisher": ORG,
          "blogPost": [{"@type": "BlogPosting", "headline": p['title'], "url": SITE + f"blog/{p['slug']}/", "datePublished": p['date']} for p in pub]}
    open(os.path.join(bdir, 'index.html'), 'w').write(page('Blog Incanto · Receitas, história e dicas de doces', 'Receitas, novidades, tendências e a história dos doces, da Incanto Pasticceria, confeitaria artesanal em Anápolis.', 'blog/', body, pub[0]['img'] if pub else 'img/og.jpg', ld))

    json.dump({"posts": [{"slug": p['slug'], "cat": p['cat'], "title": p['title'], "desc": p['desc'], "img": p['img'], "date": p['date']} for p in pub]},
              open(os.path.join(bdir, 'feed.json'), 'w'), ensure_ascii=False)

    pv = os.path.join(RAIZ, '_blog', 'privacidade.html')
    if os.path.exists(pv):
        os.makedirs(os.path.join(RAIZ, 'privacidade'), exist_ok=True)
        ldp = {"@context": "https://schema.org", "@type": "WebPage", "name": "Política de Privacidade e Cookies", "url": SITE + "privacidade/", "inLanguage": "pt-BR", "publisher": ORG}
        open(os.path.join(RAIZ, 'privacidade', 'index.html'), 'w').write(page('Política de Privacidade e Cookies · Incanto Pasticceria', 'Como a Incanto Pasticceria trata seus dados pessoais e usa cookies no site, conforme a LGPD.', 'privacidade/', open(pv).read(), 'img/og.jpg', ldp))

    def rfc(d): return d.strftime('%a, %d %b %Y %H:%M:%S %z')
    itens = ''.join(f'<item><title>{esc(p["title"])}</title><link>{SITE}blog/{p["slug"]}/</link><guid>{SITE}blog/{p["slug"]}/</guid><pubDate>{rfc(p["_d"])}</pubDate><description>{esc(p["desc"])}</description></item>' for p in pub)
    open(os.path.join(bdir, 'rss.xml'), 'w').write(f'<?xml version="1.0" encoding="UTF-8"?><rss version="2.0"><channel><title>Blog Incanto</title><link>{SITE}blog/</link><description>Receitas, novidades, tendências e história dos doces.</description><language>pt-BR</language>{itens}</channel></rss>')

    hoje = agora.strftime('%Y-%m-%d')
    ult = pub[0]['date'][:10] if pub else '2026-12-04'
    urls = [(SITE, ult, '1.0'), (SITE + 'blog/', ult, '0.8')] + [(SITE + f"blog/{p['slug']}/", p.get('updated', p['date'])[:10], '0.7') for p in pub] + [(SITE + 'privacidade/', '2026-12-04', '0.3')]
    open(os.path.join(RAIZ, 'sitemap.xml'), 'w').write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + '\n'.join(f'<url><loc>{u}</loc><lastmod>{m}</lastmod><priority>{pr}</priority></url>' for u, m, pr in urls) + '\n</urlset>\n')
    print(f"{len(pub)} posts publicados de {len(todos)}")


if __name__ == '__main__':
    main()
