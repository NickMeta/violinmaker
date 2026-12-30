#!/usr/bin/env python3
"""Builds the Verde preview pages (English and Swedish). Run from the repo root: python3 tools/build_verde.py
Texts follow the approved-text document. Only facts confirmed by Mikael Karpati belong here."""
import json, os, re
from urllib.parse import quote as urlq
from html import escape as esc

CSS = '20261230z'
SYMBOLS = open('tools/symbols.html').read()
SCHEMA = open('tools/schema.json').read().strip()
TEL = '<a href="tel:+46730203806">%s</a>'
MAIL = '<a href="mailto:info@karpati-violins.com">info@karpati-violins.com</a>'
GOOGLE = 'https://www.google.com/maps?cid=8876640211218472275'   # the business profile with its reviews
REVIEW = 'https://g.page/r/CVMdoNw9KTB7EBM/review'
MAP = 'https://www.google.com/maps/search/?api=1&amp;query=Karpati+Violins+Bollhusgr%C3%A4nd+3C+Stockholm'
PAGES = ['index', 'instrumentsales', 'bows', 'service', 'about', 'gallery', 'blog', 'contact']   # same addresses as the live site; bows and about are new

L = {
 'en': dict(phone='+46 73-020 38 06', nav=dict(index='Home', instrumentsales='Instruments', bows='Bows', service='Repair', about='About', gallery='Gallery', blog='Blog', contact='Contact'),
            other='Svenska', main='Main', home='Karpati Violins, home', call='Call Mikael', find='Find the way', visit='Visit the workshop',
            hours='Monday to Friday, 9 to 17, by appointment.', hours_short='Mon to Fri 9–17, by appointment', footnav='Footer', addr='Karpati Violins AB, Bollhusgränd 3C, 111 31 Stockholm'),
 'sv': dict(phone='073-020 38 06', nav=dict(index='Hem', instrumentsales='Instrument', bows='Stråkar', service='Reparation', about='Om Mikael', gallery='Galleri', blog='Blogg', contact='Kontakt'),
            other='English', main='Huvudmeny', home='Karpati Violins, startsida', call='Ring Mikael', find='Hitta hit', visit='Besök verkstaden',
            hours='Måndag till fredag, 9 till 17, efter överenskommelse.', hours_short='Mån–fre 9–17, efter överenskommelse', footnav='Sidfot', addr='Karpati Violins AB, Bollhusgränd 3C, 111 31 Stockholm'),
}

SITE = 'https://www.karpati-violins.com'
SHARE = 'https://nickmeta.github.io/violinmaker'   # where link pictures are fetched. AT LAUNCH: change to SITE
UP = ''        # '../' while a blog post is built, because posts live one folder down
ALT = None     # {lang: path} for a page whose address differs between the languages

def root(lang): return UP + ('../' if lang == 'en' else '../../')
def url(lang, page):
    '''Final public address, the same as on the old Wix site (posts keep their Swedish letters, percent-encoded).'''
    return SITE + ('/sv' if lang == 'sv' else '') + ('' if page == 'index' else '/' + urlq(page)) + ('/' if lang == 'en' and page == 'index' else '')
def img(lang, name, alt, cls='', style='', eager=False):
    if name.startswith('v-') and '?' not in name: name += '?v=10'   # graded photos, 29 Dec 2026
    return f'<img src="{root(lang)}assets/img/{name}" alt="{esc(alt)}"' + ('' if eager else ' loading="lazy"') + (f' class="{cls}"' if cls else '') + (f' style="{style}"' if style else '') + '>'
def bg(lang, name, style): return f'<img class="bg" src="{root(lang)}assets/img/line-{name}.{"svg?v=2" if name in ("fholes", "scroll", "bridge") else "webp"}" alt="" loading="lazy" style="{style}">'
def mark(style): return f'<svg class="bg" aria-hidden="true" style="{style}"><use href="#fh-pair"/></svg>'
def ps(t): return ''.join(f'<p>{x}</p>' for x in t)
def quote(q, who, lang=None, cls=''):
    a = '“%s”' if (lang or 'en') == 'en' else '”%s”'
    return f'<blockquote{f" class={chr(34)}{cls}{chr(34)}" if cls else ""}{f" lang={chr(34)}{lang}{chr(34)}" if lang else ""}>{a % q}<footer>{who}</footer></blockquote>'
def price(rows): return '<div class="prices">' + ''.join(f'<div class="price"><span>{a}</span><b>{b}</b></div>' for a, b in rows) + '</div>'

def bar(lang, page):
    t = L[lang]; other = 'sv' if lang == 'en' else 'en'
    def a(p): return f'<a href="{UP}{p}.html"' + (' aria-current="page"' if p == page else '') + f'>{t["nav"][p]}</a>'
    sw = UP + ('sv/' if lang == 'en' else '../') + (ALT[other] if ALT else page) + '.html'
    return f'''<header class="bar">
<nav aria-label="{t['main']}">{''.join(a(p) for p in ('instrumentsales','bows','service','about'))}</nav>
<a class="crest" href="{UP}index.html" aria-label="{t['home']}"><svg aria-hidden="true"><use href="#fh-ring"/></svg><span>KARPATI VIOLINS</span></a>
<nav class="right" aria-label="{t['nav']['contact']}">{''.join(a(p) for p in ('gallery','blog','contact'))}<a href="{sw}" lang="{other}" hreflang="{other}">{t['other']}</a></nav>
</header>'''

def foot(lang):
    t = L[lang]; m = '<svg width="14" height="14"><use href="#fh-pair"/></svg>'
    links = ''.join(f'<a href="{UP}{p}.html">{t["nav"][p]}</a>' for p in PAGES[1:])
    ig, fb = 'https://www.instagram.com/karpati_violins/', 'https://www.facebook.com/karpativiolins'
    return f'''<footer class="green end">
<div class="wrap">
<div class="rule" aria-hidden="true"><span></span>{m}<span></span></div>
<div class="feet">
<a class="crest" href="{UP}index.html" aria-label="{t['home']}"><svg aria-hidden="true"><use href="#fh-ring"/></svg><span>KARPATI VIOLINS</span></a>
<p>Karpati Violins AB<br>Bollhusgränd 3C, 111 31 Stockholm<br>{t['hours_short']}</p>
<p>{TEL % t['phone']}<br>{MAIL}</p>
</div>
<div class="sole">
<nav aria-label="{t['footnav']}">{links}<a href="{UP}privacy.html">{"Privacy" if lang == "en" else "Integritet"}</a></nav>
<div class="marks"><a href="{ig}" aria-label="Instagram"><svg aria-hidden="true"><use href="#i-instagram"/></svg></a><a href="{fb}" aria-label="Facebook"><svg aria-hidden="true"><use href="#i-facebook"/></svg></a><a class="nlc-site" href="https://www.nicklaskarpaty.com" target="_blank" rel="nofollow noopener" aria-label="Site by Nordic Light">Site by <img src="'''+root(lang)+'''assets/img/site-by-n.svg" width="32" height="32" alt="" loading="lazy"></a></div>
</div>
</div>
</footer>'''

def visit(lang, h='h2', film=False):
    t = L[lang]
    alt = 'The workshop on Bollhusgränd, with Mikael Karpati in the doorway' if lang == 'en' else 'Verkstaden på Bollhusgränd, med Mikael Karpati i dörren'
    media = img(lang, 'v-street.jpg', alt, 'photo')
    if film:
        alt = 'Mikael Karpati steps out of the workshop door at Bollhusgränd 3C with a violin' if lang == 'en' else 'Mikael Karpati kommer ut genom dörren på Bollhusgränd 3C med en fiol'
        media = f'<video class="photo" src="{root(lang)}assets/video/verde-door.mp4" poster="{root(lang)}assets/video/verde-door.jpg" autoplay muted loop playsinline preload="metadata" aria-label="{alt}"></video>'
    return f'''<section class="visit ebony" id="visit">
{media}
{mark('right:-150px;bottom:-190px;width:620px;height:620px;opacity:.06')}
<div class="txt">
<{h}>Bollhusgränd&nbsp;3C<br>Gamla stan</{h}>
<p>{t['hours']}</p>
<p>{TEL % t['phone']}<br>{MAIL}</p>
<div><a class="btn" href="{MAP}">{t['find']}</a></div>
</div>
</section>'''

BUILT = []
def shell(lang, page, title, desc, body, extra='', og=None, kind='website'):
    r = root(lang); alts = ALT or {'en': page, 'sv': page}; me = url(lang, page)
    pic = SHARE + '/assets/' + (og or 'img/dela-karpati.jpg')
    seo = f'''<link rel="canonical" href="{me}">
<link rel="alternate" hreflang="en-gb" href="{url('en', alts['en'])}">
<link rel="alternate" hreflang="sv-se" href="{url('sv', alts['sv'])}">
<link rel="alternate" hreflang="x-default" href="{url('en', alts['en'])}">
<link rel="alternate" type="application/rss+xml" title="Karpati Violins" href="{SITE}/blog-feed.xml">
<meta property="og:type" content="{kind}">
<meta property="og:site_name" content="Karpati Violins">
<meta property="og:locale" content="{'en_GB' if lang == 'en' else 'sv_SE'}">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{me}">
<meta property="og:image" content="{pic}">{'' if og else chr(10) + '<meta property="og:image:width" content="1200">' + chr(10) + '<meta property="og:image:height" content="630">'}
<meta name="twitter:card" content="summary_large_image">
<meta name="google-site-verification" content="IXbR-lTUgvjifmqESAXM42OLSAKafA49xUT2xgtj0XY">'''
    html = f'''<!doctype html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<!-- PREVIEW BUILD: keep out of search until launch on karpati-violins.com -->
<meta name="robots" content="noindex, nofollow">
<meta name="theme-color" content="#1C1A18">
{seo}
<link rel="icon" href="{r}assets/favicon-kit.svg" type="image/svg+xml">
<link rel="preload" href="{r}assets/fonts/im-fell-english-latin-400-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{r}assets/verde.css?v={CSS}">
{extra}</head>
<body>
{SYMBOLS}
{body}
{foot(lang)}
<script>
if (matchMedia('(prefers-reduced-motion: reduce)').matches) document.querySelectorAll('video').forEach(function (v) {{ v.removeAttribute('autoplay'); v.pause(); }});
document.addEventListener('play', function (ev) {{ if (ev.target.controls) document.querySelectorAll('video[controls]').forEach(function (v) {{ if (v !== ev.target) v.pause(); }}); }}, true);
</script>
</body>
</html>
'''
    p = f'verde/{"sv/" if lang == "sv" else ""}{page}.html'; BUILT.append((lang, page, alts))
    os.makedirs(os.path.dirname(p), exist_ok=True); open(p, 'w').write(html)

def head(lang, page, colour, h1, lead, pic, more='', deco=''):
    return f'''<div class="{colour} top">
{deco}
{bar(lang, page)}
<div class="wrap head">
<div class="stack"><h1>{h1}</h1>{ps(lead)}{more}</div>
{pic}
</div>
</div>'''

def rows(items): return '<div class="rows">' + ''.join(f'<div><h3>{h}</h3><div class="stack">{ps(t)}</div></div>' for h, t in items) + '</div>'

def look(lang):
    e = lambda a, b: a if lang == 'en' else b
    return f'''<dialog class="look" aria-label="{e('Picture from the workshop','Bild från verkstaden')}">
<figure><img alt=""><figcaption></figcaption></figure>
<button type="button" class="prev" aria-label="{e('Previous picture','Föregående bild')}"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M15 4l-8 8 8 8"/></svg></button>
<button type="button" class="nxt" aria-label="{e('Next picture','Nästa bild')}"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M9 4l8 8-8 8"/></svg></button>
<button type="button" class="shut" aria-label="{e('Close','Stäng')}"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 5l14 14M19 5L5 19"/></svg></button>
</dialog>
<script>
(function () {{
  var d = document.querySelector('.look'), a = [].slice.call(document.querySelectorAll('.mosaic a, .strip a, .gal a')), im = d.querySelector('img'), c = d.querySelector('figcaption'), n = 0;
  if (!d.showModal) return;
  function show(k) {{ n = (k + a.length) % a.length; var t = a[n].querySelector('img').alt; im.removeAttribute('src'); im.src = a[n].href; im.alt = t; c.textContent = t; }}
  a.forEach(function (x, k) {{ x.addEventListener('click', function (ev) {{ if (ev.metaKey || ev.ctrlKey) return; ev.preventDefault(); show(k); d.showModal(); }}); }});
  d.querySelector('.prev').onclick = function () {{ show(n - 1); }};
  d.querySelector('.nxt').onclick = function () {{ show(n + 1); }};
  d.querySelector('.shut').onclick = function () {{ d.close(); }};
  d.addEventListener('click', function (ev) {{ if (ev.target === d || ev.target.tagName === 'FIGURE') d.close(); }});
  d.addEventListener('keydown', function (ev) {{ if (ev.key === 'ArrowLeft') show(n - 1); if (ev.key === 'ArrowRight') show(n + 1); }});
}})();
</script>'''

def pick(lang, en, sv): return en if lang == 'en' else sv

# ---------------------------------------------------------------- home
# Google reviews: the English is the reviewer's own wording, the Swedish is our translation
RV = [('If you are looking for a new made viola that sounds and feels like an old italian? This is the place. I’m so happy with my Karpati viola, made after Matteo Gofriller 1712.',
       'Letar du efter en nybyggd altfiol som låter och känns som en gammal italienare? Då har du kommit rätt. Jag är så glad för min Karpati-altfiol, byggd efter Matteo Gofriller 1712.', 'Ron Evans', 'viola', 'altfiol'),
      ('I have had my bow rehaired at many ateliers and I must say this is the most detailed, perfectly made and with extra care.',
       'Jag har låtit tagla om min stråke hos många ateljéer, och det här är det mest noggranna arbetet av alla, perfekt utfört och med extra omsorg.', 'Daniel Wikslund', 'bow rehair', 'omtagling'),
      ('Crack in my Italian violin was repaired with great skill and compassion and interst to preserve the originality of the instrument.',
       'Sprickan i min italienska fiol lagades med stor skicklighet och känsla, och med omtanke om att bevara instrumentet i original.', 'Jan Huggare', 'restoration', 'restaurering')]
ULF = '<a href="https://ulferiksson.com/" target="_blank" rel="noopener">Ulf Eriksson Violins</a>'
PLAYERS = [('lozakovich','Daniel Lozakovich'), ('simonsson','Jonna Simonsson'), ('saeter','Ann Hou Saeter')]
def home(lang):
    e = lambda a, b: pick(lang, a, b); t = L[lang]; r = root(lang)
    rv = lambda x, c='': quote(e(x[0], x[1]), x[2] + ', ' + e(x[3], x[4]), 'sv' if lang == 'sv' else None, c)
    b = f'''<section class="hero" id="top">
<video src="{r}assets/video/verde-hero.mp4?v=5" poster="{r}assets/video/verde-hero.jpg?v=5" autoplay muted loop playsinline preload="auto" aria-label="{e('Mikael Karpati outside the workshop, turning a varnished violin in his hands','Mikael Karpati utanför verkstaden, vänder på en lackad fiol i händerna')}"></video>
{bar(lang, 'index')}
<div class="hero-txt">
<h1>{e('Violins, violas and cellos, made in Stockholm’s Old Town','Fioler, altfioler och cello, byggda i Gamla stan i Stockholm')}</h1>
<p>{e('Around fifteen instruments a year, after Guarneri, Stradivari, Goffriller and other models.','Omkring femton instrument om året, efter Guarneri, Stradivari, Goffriller och andra modeller.')}</p>
<div><a class="btn" href="#visit">{t['visit']}</a></div>
</div>
</section>

<main>
<div class="papper">
<div class="wrap trip">
{img(lang,'v-front.jpg',e('Front of a violin on the workbench','Framsidan av en fiol på arbetsbänken'))}
{img(lang,'v-mikael-violin.jpg',e('Mikael Karpati outside the workshop, looking down at a violin in his hands','Mikael Karpati utanför verkstaden, med en fiol i händerna'),style='object-position:50% 30%')}
{img(lang,'v-scroll.jpg',e('Scroll and pegs of a violin seen from behind','Snäcka och stämskruvar på en fiol, bakifrån'),style='object-position:50% 60%')}
</div>
<section class="sec" id="reviews" aria-label="{e('Google reviews','Recensioner på Google')}">
{mark('left:-150px;top:50px;width:580px;height:580px;opacity:.055')}
<div class="wrap rev">
{rv(RV[0], 'lead')}
<div class="stack">
{rv(RV[1])}
{rv(RV[2])}
<a class="google" href="{GOOGLE}" aria-label="{e('Karpati Violins on Google, 5.0 out of 5 from 39 reviews','Karpati Violins på Google, 5,0 av 5 från 39 recensioner')}"><svg class="g" aria-hidden="true"><use href="#i-google"/></svg><b>{e('5.0','5,0')}</b><span class="stars" aria-hidden="true">{'<svg><use href="#i-star"/></svg>' * 5}</span><span>{e('39 Google reviews','39 recensioner på Google')}</span></a>
{e('','<p class="note">Recensionerna är översatta från engelska.</p>')}
<div><a class="btn" href="{REVIEW}">{e('Write a review','Skriv en recension')}</a></div>
</div>
</div>
</section>
<section class="played" id="played">
<div class="wrap">
<h2>{e('Players include','Spelas av bland andra')}</h2>
<div class="players">
{''.join(f'<figure><video src="{r}assets/video/{f}.mp4" poster="{r}assets/video/{f}.jpg" controls playsinline preload="none" aria-label="{e("Film: " + n + " plays a Karpati violin", "Film: " + n + " spelar på en Karpati-fiol")}"></video><figcaption>{n}</figcaption></figure>' for f, n in PLAYERS)}
</div>
</div>
</section>
</div>

<section class="sec ebony" id="workshop">
{bg(lang,'outline','right:-420px;top:-330px;height:1250px;transform:rotate(24deg);opacity:.13')}
<div class="wrap">
<div class="shop">
<h2>{e('The workshop','Verkstaden')}</h2>
<p>{e('Spruce from the Alps, maple from Bosnia and Transylvania. The wood is between 30 and 150 years old.','Gran från Alperna, lönn från Bosnien och Transsylvanien. Träet är mellan 30 och 150 år gammalt.')}</p>
<p>{e('Mikael makes most of his varnish himself, from cold-pressed linseed oil and natural tree resins.','Mikael gör det mesta av lacken själv, av kallpressad linolja och naturliga hartser.')}</p>
</div>
<div class="mosaic">
<a href="{r}assets/img/k-cello-neck.jpg?v=5" class="w2 h2">{img(lang,'k-cello-neck.jpg',e('Mikael Karpati at the workbench with the neck and body of an unvarnished cello','Mikael Karpati vid arbetsbänken med halsen och kroppen till en olackad cello'),'','object-position:50% 22%')}</a>
<a href="{r}assets/img/full-corner.jpg?v=5">{img(lang,'v-d-corner.jpg',e('Unvarnished spruce top with f-holes and purfling','Olackat granlock med f-hål och inläggning'))}</a>
<a href="{r}assets/img/full-scroll.jpg?v=6">{img(lang,'v-d-scroll.jpg',e('Scroll of a varnished violin in profile','Snäckan på en lackad fiol, i profil'))}</a>
<a href="{r}assets/img/full-bridge.jpg?v=6">{img(lang,'v-d-bridge.jpg',e('Newly cut bridge on the workbench','Nyskuret stall på arbetsbänken'))}</a>
<a href="{r}assets/img/full-whole.jpg" class="whole">{img(lang,'v-d-whole.jpg',e('Varnished violin on the workbench','Lackad fiol på arbetsbänken'),style='object-position:50% 50%')}</a>
<a href="{r}assets/img/full-tools.jpg?v=5">{img(lang,'v-d-tools.jpg',e('Wall of tools in the workshop, with the ribs of a violin on the bench in front','Verktygsväggen i verkstaden, med sargerna till en fiol på bänken framför'))}</a>
<a href="{r}assets/img/full-back.jpg?v=5">{img(lang,'v-d-back.jpg',e('Maple back of a violin','Lönnbotten på en fiol'))}</a>
<a href="{r}assets/img/full-planes.jpg?v=5">{img(lang,'v-d-planes.jpg',e('Small planes on a shelf in front of a violin body','Små hyvlar på en hylla framför en fiolkropp'))}</a>
<a href="{r}assets/img/full-shavings.jpg?v=5">{img(lang,'v-d-shavings.jpg',e('A plane among wood shavings on the workbench','En hyvel bland spån på arbetsbänken'))}</a>
</div>
</div>
</section>

<section class="sec draw" id="drawings">
{bg(lang,'fholes','right:-330px;top:50%;transform:translateY(-50%);height:1040px;opacity:.2')}
<div class="wrap">
{img(lang,'line-outline.webp',e('Construction drawing of a violin outline with compass arcs and reference points','Konstruktionsritning av en fiols kontur med cirkelbågar och mätpunkter'),'main')}
<div class="stack">
<h2>{e('After the Italian masters','Efter mästarna i Italien')}</h2>
<p>{e('Mikael builds violins and violas after Guarneri, Stradivari and other models. He builds cellos after Goffriller, Montagnana and Stradivari.','Mikael bygger fioler och altfioler efter Guarneri, Stradivari och andra modeller. Cello bygger Mikael efter modell av Goffriller, Montagnana och Stradivari.')}</p>
{img(lang,'v-fhole-floor.jpg',e('F-hole and edge of an unvarnished violin, seen from straight above against a wooden floor','F-hål och sida på en olackad fiol, sedda rakt uppifrån mot ett trägolv'),style='width:100%;max-width:520px;aspect-ratio:1;object-fit:cover;margin-top:14px')}
</div>
</div>
</section>

<section id="instruments" class="papper">
<div class="sec" style="padding:120px 0 130px;position:relative">
{bg(lang,'bridge','right:-300px;top:50%;transform:translateY(-50%);height:400px;opacity:.2')}
<div class="wrap try">
<h2>{e('Try one for a week or two before you decide','Prova i en vecka eller två innan du bestämmer dig')}</h2>
<div class="stack">
<p>{e('There are usually finished instruments in the workshop to try. A commission takes three to seven months. You pay when you have decided, not when you order.','Det brukar finnas färdiga instrument i verkstaden att prova. En beställning tar tre till sju månader. Du betalar när du har bestämt dig, inte när du beställer.')}</p>
<div class="links"><a class="btn" href="instrumentsales.html">{e('Violins, violas and cellos','Fioler, altfioler och cello')}</a><a class="btn" href="bows.html">{e('Bows','Stråkar')}</a></div>
</div>
</div>
</div>
</section>

<section class="sec lack" id="repair">
{mark('right:-210px;top:50%;width:820px;height:820px;transform:translateY(-50%);opacity:.06')}
<div class="wrap half">
{img(lang,'v-bridge-stamped.jpg',e('Bridge stamped Mikael Karpati on the workbench','Stall med stämpeln Mikael Karpati på arbetsbänken'))}
<div class="stack">
<h2>{e('If a repair would cost more than the instrument is worth, Mikael will tell you','Mikael säger till om en reparation inte lönar sig')}</h2>
{price(PRICES[lang])}
<p>{e('Urgent work comes first. If you have a concert tonight, call.','Akuta jobb går före. Har du konsert i kväll, ring.')}</p>
<div><a class="btn" href="service.html">{e('What Mikael repairs','Vad Mikael reparerar')}</a></div>
</div>
</div>
</section>

<section class="sec green" id="maker">
{bg(lang,'scroll','left:-90px;top:-70px;height:1040px;opacity:.17')}
<div class="wrap half">
<div class="stack">
<h2>Mikael Karpati</h2>
<p>{e('Trained with Jan Larsson in Sweden, then in Cremona and Australia. Own workshop in Stockholm since 2002.','Utbildad hos Jan Larsson i Sverige, sedan i Cremona och Australien. Egen verkstad i Stockholm sedan 2002.')}</p>
<div><a class="btn" href="about.html">{e('More about Mikael','Mer om Mikael')}</a></div>
</div>
<div class="vig">{img(lang,'v-doorway-half.jpg',e('Mikael Karpati in the workshop doorway looking down at a violin in his hands','Mikael Karpati i verkstadens dörr med blicken på en fiol i händerna'))}</div>
</div>
</section>

{visit(lang, film=True)}
</main>
{look(lang)}'''
    shell(lang, 'index', e('Violin Maker in Stockholm, Karpati Violins','Fiolbyggare och violinateljé i Stockholm, Karpati Violins'),
          e('Violins, violas and cellos made in Stockholm\'s Old Town. Try an instrument for one to two weeks. Repairs and bow rehairing.','Fioler, altfioler och cello byggda i Gamla stan. Prova ett instrument i en till två veckor. Reparation och omtagling av stråkar.'),
          b, f'<script type="application/ld+json">\n{SCHEMA}\n</script>\n' if lang == 'en' else '')

PRICES = {'en': [('Bow rehair with cleaning, about 1 hour','from SEK&nbsp;1,300'),('Violin service, 2 to 4 hours','from SEK&nbsp;1,500')],
          'sv': [('Omtagling av stråke med rengöring, cirka 1 timme','från 1&nbsp;300&nbsp;kr'),('Service av fiol, 2 till 4 timmar','från 1&nbsp;500&nbsp;kr')]}

# ---------------------------------------------------------------- instruments
def instruments(lang):
    e = lambda a, b: pick(lang, a, b); t = L[lang]
    b = head(lang, 'instrumentsales', 'ebony', e('Violins, violas and cellos for sale','Fioler, altfioler och cello till salu'),
      [e('There are usually one or more instruments in the workshop to try. Mikael builds to order, and also without an order.','Det finns oftast ett eller flera instrument i verkstaden att prova. Mikael bygger på beställning, men också utan.')],
      img(lang,'k-cello-body.jpg',e('Mikael Karpati with an unvarnished cello on the workbench, a carved scroll in front of him','Mikael Karpati med en olackad cello på arbetsbänken och en skuren snäcka framför sig'),eager=True,style='object-position:50% 30%'),
      f'<div><a class="btn" href="tel:+46730203806">{t["call"]}</a></div>', bg(lang,'outline','left:-380px;top:120px;height:1100px;transform:rotate(-16deg);opacity:.11'))
    b += f'''
<main>
<section class="sec papper">
{mark('right:-190px;top:-60px;width:680px;height:680px;opacity:.05')}
<div class="wrap duo">
<div class="stack"><h2>{e('New instruments','Nya instrument')}</h2>
{ps(e(['Mikael makes eight to ten violins, four or five violas and two cellos a year. The violins and violas follow Guarneri, Stradivari and other models. He builds cellos after Goffriller, Montagnana and Stradivari.','He buys only wood that is at least 30 years old, chosen for low density. The varnish differs from model to model.'],
      ['Mikael bygger åtta till tio fioler, fyra till fem altfioler och två cellor om året. Fiolerna och altfiolerna följer Guarneri, Stradivari och andra modeller. Cello bygger Mikael efter modell av Goffriller, Montagnana och Stradivari.','Han köper bara trä som är minst 30 år gammalt och väljer det för den låga densiteten. Lacken skiljer sig mellan modellerna.']))}</div>
<div class="stack"><h2>{e('Older master instruments','Äldre mästarinstrument')}</h2>
{ps(e(['Mikael also sells older master instruments at different price levels. Call or write and ask what is in the workshop now.'],['Mikael säljer även äldre mästarinstrument i olika prisklasser. Ring eller skriv och fråga vad som finns i verkstaden just nu.']))}</div>
</div>
</section>
<div class="strip big"><a href="{root(lang)}assets/img/full-row.jpg">{img(lang,'v-row.jpg',e('Violins hanging in a row in the workshop','Fioler på rad i verkstaden'),style='object-position:60% 45%')}</a><a href="{root(lang)}assets/img/full-front.jpg">{img(lang,'v-front-whole.jpg',e('Varnished violin on the workbench, violins hanging behind it','Lackad fiol på arbetsbänken, med fioler på rad bakom'))}</a><a href="{root(lang)}assets/img/v-scroll-side.jpg?v=8">{img(lang,'v-scroll-side.jpg',e('Carved cello scroll beside an unvarnished cello body','Skuren cellosnäcka bredvid en olackad cellokropp'))}</a></div>
<section class="sec green">
{bg(lang,'scroll','right:-60px;bottom:-160px;height:900px;opacity:.12')}
<div class="wrap">
{rows(e([('Trying an instrument',['You can borrow an instrument for one to two weeks before you decide.']),
 ('Ordering an instrument',['Many who order have played an instrument that belongs to someone they know and want the same model. A commission takes three to seven months.']),
 ('Price and payment',['Prices are on request. You pay when you have decided, not when you order.']),
 ('Do you rent out instruments?',['No. Instruments are for sale only.']),
 ('Copenhagen',[f'{ULF} is Mikael’s dealer in Copenhagen.'])],
 [('Prova ett instrument',['Du får låna ett instrument i en till två veckor innan du bestämmer dig.']),
 ('Beställa ett instrument',['Många som beställer har provat ett instrument hos någon de känner och vill ha samma modell. En beställning tar tre till sju månader.']),
 ('Pris och betalning',['Pris på förfrågan. Du betalar när du har bestämt dig, inte när du beställer.']),
 ('Hyr ni ut instrument?',['Nej, instrumenten är bara till salu.']),
 ('Köpenhamn',[f'{ULF} är Mikaels återförsäljare i Köpenhamn.'])]))}
</div>
</section>
<section class="sec papper" aria-label="{e('Reviews','Recensioner')}">
<div class="wrap duo quotes">
{e(quote('I have played one of his instruments since 2016 and have always been very satisfied. Excellent service, and a genuinely nice person.','Axel Borgqvist')+quote('Since 2013 I have played a Karpati violin. Craftsmanship, attention to detail, and instruments of the highest quality — you are in safe hands.','Yngve Hilding'),
   quote('Jag har spelat på en av Mikaels egna fioler i snart 1 år och är supernöjd. […] Min fiol har en väldigt varm och klar klang.','Kaspian Thomsson','sv')+quote('Mikael Karpati har byggt min underbara viola som jag är mer än nöjd med. Klangen har utvecklats så fint vilket många har påpekat.','Anna Bogren','sv'))}
</div>
</section>
{visit(lang)}
</main>
{look(lang)}'''
    shell(lang,'instrumentsales',e('Violins, Violas and Cellos for Sale in Stockholm','Köpa fiol, altfiol eller cello i Stockholm'),
      e('New instruments by Mikael Karpati and older master instruments. Borrow one for one to two weeks. Commissions take three to seven months.','Nya instrument av Mikael Karpati och äldre mästarinstrument. Låna hem i en till två veckor. En beställning tar tre till sju månader.'),b)

# ---------------------------------------------------------------- bows
def bows(lang):
    e = lambda a, b: pick(lang, a, b); t = L[lang]
    b = head(lang,'bows','green',e('Master bows for violin, viola and cello','Mästarstråkar för fiol, altfiol och cello'),
      [e('Mikael sells master bows, most of them French. Call or write and ask what is in the workshop now.','Mikael säljer mästarstråkar, de flesta franska. Ring eller skriv och fråga vad som finns i verkstaden just nu.')],
      img(lang,'v-mikael-bow.jpg',e('Mikael Karpati at the workbench, holding up the horsehair of a bow','Mikael Karpati vid arbetsbänken, håller upp taglet till en stråke'),eager=True,style='object-position:40% 20%'),
      f'<div><a class="btn" href="tel:+46730203806">{t["call"]}</a></div>', mark('left:-220px;bottom:-260px;width:760px;height:760px;opacity:.05'))
    b += f'''
<main>
<section class="sec papper">
<div class="wrap half">
<div class="stack"><h2>{e('Trying a bow','Prova en stråke')}</h2>
{ps(e(['You can borrow a bow for one to two weeks before you decide. Bring your own instrument if you want to try bows in the workshop.'],['Du får låna en stråke i en till två veckor innan du bestämmer dig. Ta med ditt eget instrument om du vill prova stråkar i verkstaden.']))}
<h2 style="padding-top:34px">{e('Strings, cases and accessories','Strängar, fodral och tillbehör')}</h2>
{ps([e('There are often different cases, strings and accessories for sale.','Det finns ofta olika fodral, strängar och tillbehör till försäljning.')])}</div>
{img(lang,'s-strake-hand.jpg',e('A hand holding the frog of a bow, with the horsehair loose','En hand håller i froschen på en stråke, med taglet löst'),style='object-position:50% 0')}
</div>
</section>
<section class="sec lack">
{bg(lang,'outline','right:-300px;top:-260px;height:1150px;transform:rotate(18deg);opacity:.13')}
<div class="wrap duo">
<div class="stack"><h2>{e('Bow rehair','Omtagling av stråke')}</h2>
{ps(e(['A rehair with cleaning takes about one hour and costs from SEK 1,300. Mikael also repairs bows.'],['Behöver stråken nytt tagel? Omtagling med rengöring tar cirka en timme och kostar från 1&nbsp;300 kr. Mikael reparerar också stråkar.']))}</div>
{quote(e(RV[1][0],RV[1][1]),e('Daniel Wikslund','Daniel Wikslund, översatt från engelska'),e(None,'sv'),'lead')}
</div>
</section>
{visit(lang)}
</main>'''
    shell(lang,'bows',e('French Violin, Viola and Cello Bows, Stockholm','Fiolstråkar och byte av tagel i Stockholm'),
      e('Master bows, most of them French. Borrow a bow for one to two weeks. Bow rehair with cleaning from SEK 1,300, about one hour.','Mästarstråkar för fiol, altfiol och cello, de flesta franska. Låna hem i en till två veckor. Omtagling med rengöring från 1 300 kr.'),b)

# ---------------------------------------------------------------- repair
def service(lang):
    e = lambda a, b: pick(lang, a, b); t = L[lang]
    ul = lambda x: '<ul>' + ''.join(f'<li>{i}</li>' for i in x) + '</ul>'
    b = head(lang,'service','lack',e('Violin, viola and cello repair in Stockholm','Reparation av fiol, altfiol och cello i Stockholm'),
      [e('Mikael takes on most repairs, from a new bridge to a cracked top.','Mikael reparerar och renoverar fioler, altfioler och cello. Han tar emot de flesta arbeten, från ett nytt stall till ett sprucket lock.')],
      img(lang,'v-bridge-stamped.jpg',e('Bridge stamped Mikael Karpati on the workbench','Stall med stämpeln Mikael Karpati på arbetsbänken'),eager=True),
      price(PRICES[lang]) + f'<div><a class="btn" href="tel:+46730203806">{t["call"]}</a></div>', mark('left:-240px;top:200px;width:760px;height:760px;opacity:.05'))
    b += f'''
<main>
<section class="sec papper">
{bg(lang,'scroll','right:-60px;top:-40px;height:820px;opacity:.12')}
<div class="wrap duo">
<div class="stack"><h2>{e('Common work','Vanliga arbeten')}</h2>{ul(e(['Planing the fingerboard','New soundpost or bridge','Peg adjustment','Cleaning','Tonal adjustment','Regluing open seams between ribs and top','Bow rehair and bow repair'],['Hyvling av greppbrädan','Ny ljudpinne eller nytt stall','Justering av stämskruvar','Rengöring','Klangjustering','Limning av öppningar mellan sarg och lock','Omtagling och reparation av stråkar']))}
<h2 style="padding-top:34px">{e('Free assessment','Kostnadsfri bedömning')}</h2>
{ps([e('Having an instrument assessed is free. It cannot be done over the phone. Book a time and bring the instrument in, and Mikael will go through what needs to be done.','Det kostar inget att få ett instrument bedömt. Det går inte att göra på telefon. Boka en tid och kom in med instrumentet, så går Mikael igenom vad som behöver göras.')])}</div>
<div class="stack"><h2>{e('Larger work','Större arbeten')}</h2>{ul(e(['Cracks','Neck resets','Soundpost patches'],['Sprickor','Omsättning av hals','Ljudpinnefoder']))}
<h2 style="padding-top:34px">{e('Waiting time','Väntetid')}</h2>
{ps([e('The waiting time is between one day and a few weeks. Urgent work comes first. If you need the instrument for a concert the same day, call.','Väntetiden är mellan en dag och några veckor. Akuta jobb går före. Behöver du instrumentet till en konsert samma dag, ring.')])}</div>
</div>
</section>
<section class="sec green">
{bg(lang,'fholes','left:-200px;bottom:-220px;width:1100px;height:auto;opacity:.12')}
<div class="wrap half">
{img(lang,'v-mikael-ruler.jpg',e('Mikael Karpati checks the edge of a piece of wood with a steel ruler','Mikael Karpati kontrollerar kanten på ett trästycke med en stållinjal'),style='height:auto;aspect-ratio:16/9')}
<div class="stack"><h2>{e('When a repair is not worth it','När en reparation inte lönar sig')}</h2>
{ps([e('If a repair would cost much more than the instrument is worth, Mikael says so. Sometimes it is better to buy another instrument, new or used.','Ibland kostar reparationen mer än instrumentet är värt. Då säger Mikael det. Det kan vara bättre att köpa ett annat instrument, nytt eller begagnat.')])}
<div><a class="btn" href="instrumentsales.html">{e('Violins, violas and cellos','Fioler, altfioler och cello')}</a></div>
{e('<div style="padding-top:26px">'+quote('Crack in my Italian violin was repaired with great skill and compassion and interst to preserve the originality of the instrument.','Jan Huggare')+'</div>','')}</div>
</div>
</section>
{visit(lang)}
</main>'''
    shell(lang,'service',e('Violin Repair and Bow Rehair in Stockholm','Fiolreparation och omtagling av stråke i Stockholm'),
      e('Repair of violins, violas, cellos and bows in the Old Town. Bow rehair from SEK 1,300. Violin service from SEK 1,500. Urgent work comes first.','Reparation av fiol, altfiol, cello och stråke i Gamla stan. Omtagling från 1 300 kr. Service av fiol från 1 500 kr. Akuta jobb går före.'),b)

# ---------------------------------------------------------------- about
def about(lang):
    e = lambda a, b: pick(lang, a, b)
    b = head(lang,'about','ebony',e('Mikael Karpati, violin maker in Stockholm since 2002','Mikael Karpati, fiolbyggare i Stockholm sedan 2002'),
      e(['Mikael began in 1995 with the violin maker Jan Larsson in Lima, Dalarna, and stayed for three and a half years. In 1998 he worked in Cremona under Giorgio Grisales and Edgar Russ. From 1999 to 2001 he worked in Australia with John Simmers.','In 2000 he received a prize from the Royal Swedish Academy of Music. He opened his own workshop in 2002.'],
        ['Mikael började 1995 hos fiolbyggaren Jan Larsson i Lima, Dalarna, och stannade i tre och ett halvt år. 1998 arbetade han i Cremona hos Giorgio Grisales och Edgar Russ. Mellan 1999 och 2001 arbetade han i Australien hos John Simmers.','År 2000 fick han pris från Kungliga Musikaliska Akademien. Han öppnade egen verkstad 2002.']),
      img(lang,'v-mikael-cello.jpg',e('Mikael Karpati beside an unvarnished cello, violins on the wall behind him','Mikael Karpati bredvid en olackad cello, med fioler på väggen bakom'),eager=True,style='object-position:50% 40%'),
      '', bg(lang,'outline','left:-420px;top:60px;height:1200px;transform:rotate(-14deg);opacity:.11'))
    b += f'''
<main>
<section class="sec papper">
{bg(lang,'scroll','left:-250px;top:-60px;height:640px;opacity:.13')}
<div class="wrap listen">
{e('<h2>What he listens for</h2><blockquote class="big">“How far it carries in the hall, evenness across the range, the overtones. That’s what I listen for.”</blockquote>','<h2>Vad han lyssnar efter</h2><p class="big">Ljudet ska vara jämnt och kraftfullt, bära långt ut i salen och ha fina övertoner.</p>')}
{ps([e('A new instrument should feel played in from the start. Mikael puts that down largely to the wood, and he takes his time choosing it.','Ett nytt instrument ska kännas inspelat från början. Det beror till stor del på träet, säger Mikael, och han tar tid på sig att välja det.')])}
</div>
</section>
<section class="sec green">
{bg(lang,'fholes','right:-930px;bottom:-190px;width:1150px;height:auto;opacity:.18')}
<div class="wrap half">
{img(lang,'k-plane.jpg',e('Small brass plane on a spruce top, beside the purfling','Liten mässingshyvel på ett granlock, bredvid inläggningen'),'square')}
<div class="stack"><h2>{e('Wood and varnish','Trä och lack')}</h2>
{ps(e(['The spruce comes from the Alps, the maple from Bosnia and Transylvania. It is between 30 and 150 years old.','Before varnishing, Mikael treats the wood with mineral salts. He makes most of the varnish himself, from cold-pressed linseed oil and natural tree resins. He follows the way Stradivari worked in eighteenth-century Cremona.'],
 ['Granen kommer från Alperna, lönnen från Bosnien och Transsylvanien. Träet är mellan 30 och 150 år gammalt.','Innan instrumentet lackas behandlar Mikael träet med mineralsalter. Det mesta av lacken gör han själv, av kallpressad linolja och naturliga hartser. Han följer Stradivaris sätt att arbeta i 1700-talets Cremona.']))}</div>
</div>
</section>
<section class="sec lack">
<div class="wrap half">
<div class="stack"><h2>{e('The workshop','Verkstaden')}</h2>
{ps([e('Mikael usually works alone. The workshop is on Bollhusgränd in the Old Town, near the Royal Palace.','Mikael arbetar oftast ensam. Verkstaden ligger på Bollhusgränd i Gamla stan, nära Slottet.')])}</div>
{img(lang,'s-mikael-hyvlar.jpg',e('Mikael Karpati planes the edge of a piece of wood in the workshop','Mikael Karpati hyvlar kanten på ett trästycke i verkstaden'),style='height:auto;aspect-ratio:16/10')}
</div>
</section>
{visit(lang)}
</main>'''
    shell(lang,'about',e('Mikael Karpati, Violin Maker Trained in Cremona','Mikael Karpati, fiolbyggare utbildad i Cremona'),
      e('Trained with Jan Larsson in Sweden and in Cremona with Giorgio Grisales and Edgar Russ. Own workshop in Stockholm since 2002.','Utbildad hos Jan Larsson i Sverige och i Cremona hos Giorgio Grisales och Edgar Russ. Egen verkstad i Stockholm sedan 2002.'),b)

# ---------------------------------------------------------------- gallery
def gallery(lang):
    e = lambda a, b: pick(lang, a, b)
    def grp(cap, cls, items):   # thumbnail, text, whole picture (when the thumbnail is a crop)
        return f'<figure class="gal {cls}"><div>' + ''.join(f'<a href="{root(lang)}assets/img/{(x[2:] or [x[0]])[0]}?v=11">{img(lang, x[0], x[1])}</a>' for x in items) + f'</div><figcaption>{cap}</figcaption></figure>'
    b = f'''<div class="ebony top">
{bar(lang,'gallery')}
<div class="wrap" style="padding-top:64px"><h1>{e('Gallery','Galleri')}</h1></div>
</div>
<main class="ebony">
<div class="wrap gals">
{grp(e('The workshop on Bollhusgränd','Verkstaden på Bollhusgränd'),'g3',[('v-doorway-half.jpg',e('Mikael Karpati in the workshop doorway, looking at a violin','Mikael Karpati i verkstadens dörr, tittar på en fiol')),('v-front.jpg',e('Front of a violin on the workbench','Framsidan av en fiol på arbetsbänken')),('v-mikael-violin.jpg',e('Mikael Karpati outside the workshop with a violin','Mikael Karpati utanför verkstaden med en fiol'))])}
{grp(e('Mikael at the workbench','Mikael vid arbetsbänken'),'g3',[('g-hyvla.jpg',e('Mikael Karpati planes the edge of a piece of wood','Mikael Karpati hyvlar kanten på ett trästycke'),'full-hyvla.jpg'),('g-linjal.jpg',e('Mikael Karpati sights along a steel ruler','Mikael Karpati siktar längs en stållinjal'),'full-linjal.jpg'),('g-limma.jpg',e('Mikael Karpati brushes glue on two pieces of wood','Mikael Karpati penslar lim på två trästycken'),'full-limma.jpg')])}
{grp(e('Mikael setting the neck of a cello, after a model by Goffriller','Mikael gör en halsinsättning på en cello, efter modell av Goffriller'),'g2 even',[('v-cello-bench-crop.jpg',e('Mikael Karpati leaning over an unvarnished cello body','Mikael Karpati lutad över en olackad cellokropp')),('v-cello-neck.jpg',e('Mikael Karpati holding the neck beside the cello body','Mikael Karpati håller halsen bredvid cellokroppen'))])}
{grp(e('Scroll','Snäcka'),'g3',[('v-scroll.jpg',e('Scroll and pegs of a violin seen from behind','Snäcka och stämskruvar på en fiol, bakifrån')),('v-scroll-shavings.jpg',e('Carved cello scroll among wood shavings','Skuren cellosnäcka bland hyvelspån')),('v-d-scroll.jpg',e('Scroll of a varnished violin in profile','Snäckan på en lackad fiol, i profil'),'full-scroll.jpg')])}
{grp(e('F-hole','F-hål'),'g2',[('g-etikett.jpg',e('F-hole of a varnished violin with the label Mikael Sandor Karpati, Anno 2020, visible inside','F-hål på en lackad fiol där etiketten Mikael Sandor Karpati, Anno 2020, syns inuti'),'full-etikett.jpg'),('k-fholes-pair.jpg',e('F-holes of three varnished violins','F-hål på tre lackade fioler'))])}
{grp(e('Bridge and tools','Stall och verktyg'),'g2',[('v-bridge-stamped.jpg',e('Bridge stamped Mikael Karpati','Stall med stämpeln Mikael Karpati')),('g-hyvlar.jpg',e('Two small brass planes and a wood shaving on the workbench','Två små mässingshyvlar och en träspån på arbetsbänken'),'full-hyvlar.jpg')])}
{grp(e('View from Gamla stan, Stockholm’s Old Town','Vy från Gamla stan'),'g3',[('g-grand1.jpg',e('Yellow and red houses along a cobbled lane in Gamla stan','Gula och röda hus längs en kullerstensgränd i Gamla stan'),'full-grand1.jpg'),('g-skeppsbron.jpg?v=2',e('Gamla stan seen across the water at dusk, with a church spire','Gamla stan sedd över vattnet i skymningen, med en kyrkspira'),'full-skeppsbron.jpg'),('g-grand2.jpg',e('Cobbled street with yellow houses in Gamla stan','Kullerstensgata med gula hus i Gamla stan'),'full-grand2.jpg')])}
</div>
</main>
{look(lang)}'''
    shell(lang,'gallery',e('Gallery, Karpati Violins in Stockholm','Galleri, Karpati Violins i Stockholm'),
      e('Photos from the workshop on Bollhusgränd in Stockholm\'s Old Town, and of a cello being built.','Bilder från verkstaden på Bollhusgränd i Gamla stan, och från ett cellobygge.'),b)

# ---------------------------------------------------------------- contact
def contact(lang):
    e = lambda a, b: pick(lang, a, b); t = L[lang]
    b = head(lang,'contact','green',e('Visit the workshop','Besök verkstaden'),
      [e('Visits are by appointment. Call or write first, Monday to Friday, 9 to 17.','Besök sker efter överenskommelse. Ring eller skriv först, måndag till fredag, 9 till 17.')],
      img(lang,'s-dorren.jpg',e('The workshop door on Bollhusgränd: a white door between grey shutters, with green plants in front','Dörren till verkstaden på Bollhusgränd: vit dörr mellan grå luckor, med gröna växter framför'),eager=True),
      f'''<address><span>Bollhusgränd 3C, 111 31 Stockholm</span><span>{TEL % t['phone']}</span><span>{MAIL}</span></address>
<p>{e('The workshop is in the Old Town, near the Royal Palace. The nearest metro station is Gamla stan. If you need an instrument repaired for a concert the same day, call.','Violinateljén ligger i Gamla stan, nära Slottet. Närmaste tunnelbana är Gamla stan. Behöver du ett instrument lagat till en konsert samma dag, ring.')}</p>
<p>{e('Dealer in Copenhagen: ','Återförsäljare i Köpenhamn: ')}{ULF}</p>
<div class="links"><a class="btn" href="tel:+46730203806">{t['call']}</a><a class="btn ghost" href="{MAP}">{t['find']}</a></div>''', mark('left:-240px;bottom:-300px;width:820px;height:820px;opacity:.05'))
    b = b.replace('class="green top"','class="green top full"').replace('<div class="wrap head">','<main class="wrap head">')
    b = b[::-1].replace('</div>\n</div>'[::-1], '</main>\n</div>'[::-1], 1)[::-1]
    shell(lang,'contact',e('Contact Karpati Violins, Old Town, Stockholm','Kontakta Karpati Violins i Gamla stan'),
      e('Bollhusgränd 3C, Stockholm. Monday to Friday, 9 to 17, by appointment. Call +46 73-020 38 06.','Bollhusgränd 3C, Stockholm. Måndag till fredag, 9 till 17, efter överenskommelse. Ring 073-020 38 06.'),b)

# ---------------------------------------------------------------- blog
BLOG = json.load(open('tools/blog.json')); PICS = BLOG['images']
MONTHS = dict(en='January February March April May June July August September October November December'.split(),
              sv='januari februari mars april maj juni juli augusti september oktober november december'.split())
def date(lang, iso): return f"{int(iso[8:10])} {MONTHS[lang][int(iso[5:7]) - 1]} {iso[:4]}"
def when(lang, p): return f'<time datetime="{p["pub"][:10]}">{date(lang, p["pub"])}</time>'
def posts_in(lang): return sorted((p for p in BLOG['posts'] if p['lang'] == lang), key=lambda p: p['pub'], reverse=True)
def twin(p): return next(q for q in BLOG['posts'] if q['key'] == p['key'] and q['lang'] != p['lang'])
def pic(lang, k, eager=False, style=''):
    i = PICS[k]
    return f'<img src="{root(lang)}assets/blog/{i["src"]}" width="{i["w"]}" height="{i["h"]}" alt="{esc(i[lang])}"' + ('' if eager else ' loading="lazy"') + (f' style="{style}"' if style else '') + '>'

# One line and one page to go on to, after each article. Only facts confirmed by Mikael.
NEXT = {
 'rehair': ('bows', 'Rehairing a bow costs from 1,300 kr including cleaning, and takes about an hour.', 'Bows and rehairing', 'Att tagla om en stråke kostar från 1 300 kr inklusive rengöring och tar ungefär en timme.', 'Stråkar och omtagling'),
 'buy': ('instrumentsales', 'You can take an instrument home for one to two weeks before you decide.', 'Instruments', 'Du kan låna hem ett instrument i en till två veckor innan du bestämmer dig.', 'Instrument'),
 'price': ('instrumentsales', 'Prices are given on request. You can try an instrument at home for one to two weeks.', 'Instruments', 'Pris lämnas på förfrågan. Du kan prova ett instrument hemma i en till två veckor.', 'Instrument'),
 'wood': ('about', 'Mikael Karpati has had his own workshop in Stockholm since 2002.', 'About Mikael', 'Mikael Karpati har haft egen verkstad i Stockholm sedan 2002.', 'Om Mikael'),
 'sound': ('about', 'Mikael Karpati has had his own workshop in Stockholm since 2002.', 'About Mikael', 'Mikael Karpati har haft egen verkstad i Stockholm sedan 2002.', 'Om Mikael'),
 'varnish': ('about', 'Mikael Karpati has had his own workshop in Stockholm since 2002.', 'About Mikael', 'Mikael Karpati har haft egen verkstad i Stockholm sedan 2002.', 'Om Mikael'),
 'day': ('contact', 'The workshop has moved from Baggensgatan and is now at Bollhusgränd 3C.', 'Contact', 'Verkstaden har flyttat från Baggensgatan och ligger nu på Bollhusgränd 3C.', 'Kontakt'),
 'oldtown': ('contact', 'The workshop has moved from Baggensgatan and is now at Bollhusgränd 3C.', 'Contact', 'Verkstaden har flyttat från Baggensgatan och ligger nu på Bollhusgränd 3C.', 'Kontakt'),
 'moving': ('contact', 'The move is done. You will find the workshop at Bollhusgränd 3C.', 'Contact', 'Flytten är klar. Verkstaden ligger på Bollhusgränd 3C.', 'Kontakt'),
}
VIDEO = {'dac8_g0UNnY': ('Watch the film about sorting horsehair on YouTube', 'Se filmen om hur tagel sorteras på YouTube'),
         'ndsN3b4AK8Q': ('Watch Mikael rehair a bow on YouTube', 'Se Mikael tagla om en stråke på YouTube')}

def block(lang, kind, x):
    if kind in ('ul', 'ol'): return f'<{kind}>' + ''.join(f'<li>{i}</li>' for i in x) + f'</{kind}>'
    if kind == 'video':
        t = next(v for k, v in VIDEO.items() if k in x)[lang == 'sv']
        return f'<p class="watch"><a href="{esc(x)}" target="_blank" rel="noopener"><svg width="34" height="34" viewBox="0 0 34 34" aria-hidden="true"><circle cx="17" cy="17" r="16" fill="none" stroke="currentColor"/><path d="M13.5 10.5v13l10.5-6.5z" fill="currentColor"/></svg>{t}</a></p>'
    return f'<{kind}>{x}</{kind}>'

def plist(lang, items, here=''):
    out = ''
    for p in items:
        h = f'{here}{p["slug"]}.html'
        out += f'<article><a class="pic" href="{h}" tabindex="-1" aria-hidden="true">{pic(lang, p["cover"])}</a><div><h2><a href="{h}">{p["title"]}</a></h2><p>{esc(p["desc"])}</p><p class="by">{when(lang, p)}</p></div></article>'
    return f'<div class="plist">{out}</div>'

def blog(lang):
    e = lambda a, b: pick(lang, a, b); P = posts_in(lang); f = P[0]; h = f'post/{f["slug"]}.html'
    ld = {'@context': 'https://schema.org', '@type': 'Blog', '@id': url(lang, 'blog') + '#blog', 'url': url(lang, 'blog'), 'name': e('Karpati Violins blog', 'Karpati Violins blogg'), 'inLanguage': e('en-GB', 'sv-SE'), 'publisher': {'@id': SITE + '/#business'},
          'blogPost': [{'@type': 'BlogPosting', 'headline': p['title'], 'url': url(lang, 'post/' + p['slug']), 'datePublished': p['pub']} for p in P]}
    b = f"""<div class="green top">
{bg(lang,'scroll','right:-160px;top:20px;height:900px;transform:rotate(8deg);opacity:.12')}
{bar(lang,'blog')}
<div class="wrap bloghead"><h1>{e('Blog','Blogg')}</h1><p>{e('About wood, varnish, bows and working in the Old Town. Written by Hannes Karpaty.','Om trä, lack, stråkar och arbetet i Gamla stan. Skrivet av Hannes Karpaty.')}</p></div>
</div>
<main class="papper">
<div class="wrap blogs">
{plist(lang, P, 'post/')}
</div>
</main>"""
    shell(lang, 'blog', e('Blog on Violin Making in Stockholm | Karpati Violins', 'Blogg om fiolbygge i Stockholm | Karpati Violins'),
      e('Articles from a violin maker’s workshop in Stockholm’s Old Town: choosing a violin, rehairing a bow, wood, varnish and sound.', 'Artiklar från en violinateljé i Gamla stan i Stockholm: välja fiol, tagla om stråken, trä, lack och ljud.'),
      b, '<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False) + '</script>\n')

def post(p):
    global UP, ALT
    lang = p['lang']; q = twin(p); ALT = {lang: 'post/' + p['slug'], q['lang']: 'post/' + q['slug']}; UP = '../'
    e = lambda a, b: pick(lang, a, b); me = url(lang, 'post/' + p['slug']); P = posts_in(lang); i = P.index(p); more = [P[(i + k) % len(P)] for k in (1, 2, 3)]
    og = PICS[p['og']]; page, en, enl, sv, svl = NEXT[p['key']]
    ld = {'@context': 'https://schema.org', '@graph': [
      {'@type': 'BlogPosting', '@id': me + '#article', 'mainEntityOfPage': me, 'url': me, 'headline': p['title'], 'description': p['desc'], 'inLanguage': e('en-GB', 'sv-SE'), 'datePublished': p['pub'], 'dateModified': p['mod'],
       'author': {'@type': 'Person', 'name': 'Hannes Karpaty'}, 'publisher': {'@type': 'Organization', '@id': SITE + '/#business', 'name': 'Karpati Violins', 'url': SITE + '/'},
       'image': {'@type': 'ImageObject', 'url': f"{SITE}/assets/blog/{og['src']}", 'width': og['w'], 'height': og['h']}},
      {'@type': 'BreadcrumbList', 'itemListElement': [{'@type': 'ListItem', 'position': 1, 'name': e('Blog', 'Blogg'), 'item': url(lang, 'blog')}, {'@type': 'ListItem', 'position': 2, 'name': p['title'], 'item': me}]}]}
    body = ''
    for n, s in enumerate(p['sections']):
        t = (f'<h2>{s["h"]}</h2>' if s['h'] else '') + ''.join(block(lang, k, x) for k, x in s['b'])
        figs = ''.join(f'<span style="flex:{PICS[k]["w"] / PICS[k]["h"]:.3f}">{pic(lang, k)}</span>' for k in s['f'])
        body += f'<section class="part{" pics" if figs else ""}{" two" if len(s["f"]) > 1 else ""}"><div class="txt">{t}</div>' + (f'<div class="figs">{figs}</div>' if figs else '') + '</section>\n'
    cap = f'<figcaption>{p["caption"]}</figcaption>' if p['caption'] else ''
    c = PICS[p['cover']]
    b = f"""<article>
<header class="ebony top">
{mark('left:-230px;bottom:-330px;width:800px;height:800px;opacity:.045')}
{bar(lang,'blog')}
<div class="wrap head posthead{' wide' if c['w'] > c['h'] else ''}">
<div class="stack"><p class="back"><a href="../blog.html">{e('Blog','Blogg')}</a></p><h1>{p['title']}</h1><p class="by">Hannes Karpaty, {when(lang, p)}. {e(f"{p['min']} min read", f"{p['min']} min läsning")}</p></div>
<figure>{pic(lang, p['cover'], True)}{cap}</figure>
</div>
</header>
<div class="papper"><div class="wrap post">
{body}</div></div>
</article>
<aside class="green next"><div class="wrap"><p>{e(en, sv)}</p><a class="btn" href="../{page}.html">{e(enl, svl)}</a></div></aside>
<aside class="papper"><div class="wrap blogs more"><h2 class="lbl">{e('More from the blog','Mer från bloggen')}</h2>
{plist(lang, more).replace('<h2><a','<h3><a').replace('</a></h2>','</a></h3>')}
<div><a class="btn" href="../blog.html">{e('All articles','Alla artiklar')}</a></div></div></aside>"""
    b = b.replace('<article>\n<header', '<main>\n<article>\n<header', 1).replace('</article>\n<aside class="green', '</article>\n</main>\n<aside class="green', 1)
    shell(lang, 'post/' + p['slug'], p['title'] + ' | Karpati Violins', p['desc'], b, f'<meta property="article:author" content="Hannes Karpaty">\n<meta property="article:published_time" content="{p["pub"]}">\n<meta property="article:modified_time" content="{p["mod"]}">\n<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False) + '</script>\n', 'blog/' + og['src'], 'article')
    UP = ''; ALT = None

def plain(lang, page, title, desc, h1, lead, secs):
    b = f'''<div class="green top">
{bar(lang, page)}
<div class="wrap bloghead"><h1>{h1}</h1><p>{lead}</p></div>
</div>
<main class="papper"><div class="wrap post">
''' + ''.join(f'<section class="part"><div class="txt"><h2>{h}</h2>{ps(t)}</div></section>' for h, t in secs) + '</div></main>'
    shell(lang, page, title, desc, b)
def privacy(lang):
    if lang == 'en': plain(lang, 'privacy', 'Privacy | Karpati Violins', 'How Karpati Violins handles personal data on this website and when you get in touch.', 'Privacy', 'How Karpati Violins AB handles your personal data.', [
      ('This website', ['The website has no forms, no advertising and no visitor statistics of its own, and it sets no cookies of its own. It is delivered by Cloudflare, which handles technical data such as your IP address in order to show the pages and protect the website.', 'Links to Google, YouTube, Instagram and Facebook take you to those services, where their own terms apply.']),
      ('When you call, write or leave an instrument', ['Karpati Violins uses the details you give, such as your name, phone number and e-mail, to answer you and to carry out the work. E-mail is handled in Google Workspace. Accounting documents are kept for as long as the law requires.']),
      ('Your rights', [f'You can ask which details are held about you, and ask to have them corrected or deleted. Write to {MAIL} or call {TEL % L[lang]["phone"]}. If you are not satisfied, you can complain to the Swedish Authority for Privacy Protection (IMY).']),
      ('Responsible', ['Karpati Violins AB, Bollhusgränd 3C, 111 31 Stockholm.'])])
    else: plain(lang, 'privacy', 'Integritet | Karpati Violins', 'Så hanterar Karpati Violins personuppgifter på webbplatsen och när du hör av dig.', 'Integritet', 'Så hanterar Karpati Violins AB dina personuppgifter.', [
      ('Webbplatsen', ['Webbplatsen har inga formulär, ingen reklam och ingen egen besöksstatistik, och den sätter inga egna kakor. Den levereras av Cloudflare, som hanterar tekniska uppgifter som din IP-adress för att kunna visa sidorna och skydda webbplatsen.', 'Länkar till Google, YouTube, Instagram och Facebook leder till de tjänsterna, och där gäller deras egna villkor.']),
      ('När du ringer, skriver eller lämnar in ett instrument', ['Karpati Violins använder uppgifterna du lämnar, till exempel namn, telefonnummer och mejl, för att svara dig och utföra arbetet. Mejlen hanteras i Google Workspace. Underlag till bokföringen sparas så länge lagen kräver.']),
      ('Dina rättigheter', [f'Du kan fråga vilka uppgifter som finns om dig och be att få dem rättade eller borttagna. Skriv till {MAIL} eller ring {TEL % L[lang]["phone"]}. Är du inte nöjd kan du klaga hos Integritetsskyddsmyndigheten (IMY).']),
      ('Ansvarig', ['Karpati Violins AB, Bollhusgränd 3C, 111 31 Stockholm.'])])

for lang in ('en', 'sv'):
    for f in (privacy, home, instruments, bows, service, about, gallery, blog, contact): f(lang)
for p in BLOG['posts']: post(p)

ALT = {'en': '404', 'sv': 'index'}
plain('en', '404', 'Page not found | Karpati Violins', 'The page does not exist.', 'Page not found', 'Sidan finns inte.', [
  ('In English', ['The address may have changed. Start from the <a href="index.html">front page</a> or <a href="contact.html">contact Mikael</a>.']),
  ('På svenska', ['Adressen kan ha ändrats. Börja på <a href="sv/index.html">startsidan</a> eller <a href="sv/contact.html">kontakta Mikael</a>.'])]); BUILT.pop(); ALT = None

# Files for the site root at launch: sitemap, RSS at the old address, and redirects from old Wix addresses
mod = {(p['lang'], 'post/' + p['slug']): p['mod'][:10] for p in BLOG['posts']}
open('verde/sitemap.xml', 'w').write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n' + ''.join(
  f'<url><loc>{url(l, p)}</loc>' + (f'<lastmod>{mod[l, p]}</lastmod>' if (l, p) in mod else '') + f'<xhtml:link rel="alternate" hreflang="en-gb" href="{url("en", a["en"])}"/><xhtml:link rel="alternate" hreflang="sv-se" href="{url("sv", a["sv"])}"/><xhtml:link rel="alternate" hreflang="x-default" href="{url("en", a["en"])}"/></url>\n' for l, p, a in BUILT) + '</urlset>\n')
from email.utils import format_datetime
from datetime import datetime
rfc = lambda s: format_datetime(datetime.fromisoformat(s.replace('Z', '+00:00')))
open('verde/blog-feed.xml', 'w').write(f'<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom" xmlns:dc="http://purl.org/dc/elements/1.1/"><channel><title>Karpati Violins</title><link>{SITE}/blog</link><description>Karpati Violins</description><atom:link href="{SITE}/blog-feed.xml" rel="self" type="application/rss+xml"/>\n' + ''.join(
  f'<item><title>{p["title"]}</title><link>{url(p["lang"], "post/" + p["slug"])}</link><guid>{url(p["lang"], "post/" + p["slug"])}</guid><pubDate>{rfc(p["pub"])}</pubDate><dc:creator>Hannes Karpaty</dc:creator><description>{esc(p["desc"])}</description></item>\n' for p in sorted(BLOG['posts'], key=lambda p: p['pub'], reverse=True)) + '</channel></rss>\n')
open('verde/_redirects', 'w').write('\n'.join(['/welcome / 301', '/sv/welcome /sv 301'] + [f'{l}/blog/{x}/* {l}/blog 301' for l in ('', '/sv') for x in ('page', 'categories', 'archive', 'tags', 'hash-tags')] + ['/sv/blog-feed.xml /blog-feed.xml 301'] + [f'/{x} /sitemap.xml 301' for x in ('pages-sitemap.xml', 'blog-posts-sitemap.xml', 'blog-categories-sitemap.xml', 'sv_se-sitemap.xml', 'sv_se-pages-sitemap.xml', 'sv_se-blog-posts-sitemap.xml', 'sv_se-blog-categories-sitemap.xml')]) + '\n')
print('built', len(BUILT), 'pages')
