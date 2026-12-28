#!/usr/bin/env python3
"""Builds the Verde preview pages (English and Swedish). Run from the repo root: python3 tools/build_verde.py
Texts follow the approved-text document. Only facts confirmed by Mikael Karpati belong here."""
import os, re
from html import escape as esc

CSS = '20261227b'
SYMBOLS = open('tools/symbols.html').read()
SCHEMA = open('tools/schema.json').read().strip()
TEL = '<a href="tel:+46730203806">%s</a>'
MAIL = '<a href="mailto:mikael@karpati-violins.com">mikael@karpati-violins.com</a>'
MAP = 'https://www.google.com/maps/search/?api=1&amp;query=Karpati+Violins+Bollhusgr%C3%A4nd+3C+Stockholm'
PAGES = ['index', 'instrumentsales', 'bows', 'service', 'about', 'gallery', 'contact']   # same addresses as the live site; bows and about are new

L = {
 'en': dict(phone='+46 73-020 38 06', nav=dict(index='Home', instrumentsales='Instruments', bows='Bows', service='Repair', about='About', gallery='Gallery', contact='Contact'),
            other='Svenska', main='Main', home='Karpati Violins, home', call='Call Mikael', find='Find the way', visit='Visit the workshop',
            hours='Monday to Friday, 9 to 17, by appointment.', addr='Karpati Violins AB, Bollhusgränd 3C, 111 31 Stockholm'),
 'sv': dict(phone='073-020 38 06', nav=dict(index='Hem', instrumentsales='Instrument', bows='Stråkar', service='Reparation', about='Om Mikael', gallery='Galleri', contact='Kontakt'),
            other='English', main='Huvudmeny', home='Karpati Violins, startsida', call='Ring Mikael', find='Hitta hit', visit='Besök verkstaden',
            hours='Måndag till fredag, 9 till 17, efter överenskommelse.', addr='Karpati Violins AB, Bollhusgränd 3C, 111 31 Stockholm'),
}

def root(lang): return '../' if lang == 'en' else '../../'
def img(lang, name, alt, cls='', style='', eager=False):
    return f'<img src="{root(lang)}assets/img/{name}" alt="{esc(alt)}"' + ('' if eager else ' loading="lazy"') + (f' class="{cls}"' if cls else '') + (f' style="{style}"' if style else '') + '>'
def bg(lang, name, style): return f'<img class="bg" src="{root(lang)}assets/img/line-{name}.webp" alt="" loading="lazy" style="{style}">'
def mark(style): return f'<svg class="bg" aria-hidden="true" style="{style}"><use href="#fh-pair"/></svg>'
def ps(t): return ''.join(f'<p>{x}</p>' for x in t)
def quote(q, who, lang=None, cls=''):
    a = '“%s”' if (lang or 'en') == 'en' else '”%s”'
    return f'<blockquote{f" class={chr(34)}{cls}{chr(34)}" if cls else ""}{f" lang={chr(34)}{lang}{chr(34)}" if lang else ""}>{a % q}<footer>{who}</footer></blockquote>'
def price(rows): return '<div class="prices">' + ''.join(f'<div class="price"><span>{a}</span><b>{b}</b></div>' for a, b in rows) + '</div>'

def bar(lang, page):
    t = L[lang]; other = 'sv' if lang == 'en' else 'en'
    def a(p): return f'<a href="{p}.html"' + (' aria-current="page"' if p == page else '') + f'>{t["nav"][p]}</a>'
    sw = ('sv/' if lang == 'en' else '../') + page + '.html'
    return f'''<header class="bar">
<nav aria-label="{t['main']}">{''.join(a(p) for p in ('instrumentsales','bows','service','about'))}</nav>
<a class="crest" href="index.html" aria-label="{t['home']}"><svg aria-hidden="true"><use href="#fh-ring"/></svg><span>KARPATI VIOLINS</span></a>
<nav class="right" aria-label="{t['nav']['contact']}">{''.join(a(p) for p in ('gallery','contact'))}<a href="{sw}" lang="{other}" hreflang="{other}">{t['other']}</a></nav>
</header>'''

def foot(lang):
    t = L[lang]; m = '<svg width="14" height="14"><use href="#fh-pair"/></svg>'
    links = ''.join(f'<a href="{p}.html">{t["nav"][p]}</a>' for p in PAGES[1:])
    return f'''<footer class="ebony end">
<div class="wrap">
<div class="rule" aria-hidden="true"><span></span>{(m + '<span></span>') * 5}</div>
<div class="foot"><span>{links}</span><span><a href="https://www.instagram.com/karpati_violins/">Instagram</a><a href="https://www.facebook.com/karpativiolins">Facebook</a></span></div>
<div class="foot small"><span>{t['addr']}</span><span>{TEL % t['phone']}{MAIL}</span><a class="nlc-site" href="https://www.nicklaskarpaty.com" target="_blank" rel="nofollow noopener" aria-label="Site by Nordic Light">Site by <img src="'''+root(lang)+'''assets/img/site-by-n.svg" width="24" height="24" alt="" loading="lazy"></a></div>
</div>
</footer>'''

def visit(lang, h='h2'):
    t = L[lang]
    alt = 'The workshop on Bollhusgränd, with Mikael Karpati in the doorway' if lang == 'en' else 'Verkstaden på Bollhusgränd, med Mikael Karpati i dörren'
    return f'''<section class="visit ebony" id="visit">
{img(lang, 'v-street.jpg?v=2', alt, 'photo')}
{mark('right:-150px;bottom:-190px;width:620px;height:620px;opacity:.06')}
<div class="txt">
<{h}>Bollhusgränd&nbsp;3C<br>Gamla stan</{h}>
<p>{t['hours']}</p>
<p>{TEL % t['phone']}<br>{MAIL}</p>
<div><a class="btn" href="{MAP}">{t['find']}</a></div>
</div>
</section>'''

def shell(lang, page, title, desc, body, extra=''):
    r = root(lang)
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
</script>
</body>
</html>
'''
    p = f'verde/{"sv/" if lang == "sv" else ""}{page}.html'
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

def pick(lang, en, sv): return en if lang == 'en' else sv

# ---------------------------------------------------------------- home
def home(lang):
    e = lambda a, b: pick(lang, a, b); t = L[lang]; r = root(lang)
    en = ' lang="en"' if lang == 'sv' else ''
    b = f'''<section class="hero" id="top">
<video src="{r}assets/video/verde-hero.mp4?v=2" poster="{r}assets/video/verde-hero.jpg?v=2" autoplay muted loop playsinline preload="auto" aria-label="{e('A violin on the workbench, with a row of violins hanging behind it','En fiol på arbetsbänken, med en rad fioler bakom')}"></video>
{bar(lang, 'index')}
<div class="hero-txt">
<h1>{e('Violins, violas and cellos, made in Stockholm’s Old Town','Fioler, altfioler och celli, byggda i Gamla stan i Stockholm')}</h1>
<p>{e('Around fifteen instruments a year, after Guarneri, Stradivari and Matteo Goffriller.','Omkring femton instrument om året, efter Guarneri, Stradivari och Matteo Goffriller.')}</p>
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
{mark('left:-170px;top:56px;width:700px;height:700px;opacity:.055')}
<div class="wrap rev">
<blockquote class="lead"{en}>“If you are looking for a new made viola that sounds and feels like an old italian? This is the place. I’m so happy with my Karpati viola, made after Matteo Gofriller 1712.”<footer>Ron Evans, viola</footer></blockquote>
<div class="stack">
<blockquote{en}>“I have had my bow rehaired at many ateliers and I must say this is the most detailed, perfectly made and with extra care.”<footer>Daniel Wikslund, bow rehair</footer></blockquote>
<blockquote{en}>“Crack in my Italian violin was repaired with great skill and compassion and interst to preserve the originality of the instrument.”<footer>Jan Huggare, restoration</footer></blockquote>
<p>{e('5.0 on Google from 39 reviews.','5,0 på Google av 39 recensioner.')} <a href="https://g.page/r/CVMdoNw9KTB7EBM/review">{e('Read or write one','Läs eller skriv en')}</a></p>
</div>
</div>
</section>
</div>

<section class="sec ebony" id="workshop">
{bg(lang,'outline','right:-420px;top:-330px;height:1250px;transform:rotate(24deg);opacity:.13')}
<div class="wrap">
<div class="shop">
<h2>{e('The workshop','Verkstaden')}</h2>
<p>{e('Spruce from the Alps, maple from Bosnia and Transylvania. The wood is between fifty and a hundred and fifty years old.','Gran från Alperna, lönn från Bosnien och Transsylvanien. Träet är mellan femtio och hundrafemtio år gammalt.')}</p>
<p>{e('Mikael makes most of his varnish himself, from cold-pressed linseed oil and natural tree resins.','Mikael gör det mesta av lacken själv, av kallpressad linolja och naturliga hartser.')}</p>
</div>
<div class="mosaic">
{img(lang,'k-cello-neck.jpg',e('Mikael Karpati at the workbench with the neck and body of an unvarnished cello','Mikael Karpati vid arbetsbänken med halsen och kroppen till en olackad cello'),'w2 h2','object-position:50% 22%')}
{img(lang,'v-d-corner.jpg',e('Unvarnished spruce top with f-holes and purfling','Olackat granlock med f-hål och inläggning'))}
{img(lang,'v-d-scroll.jpg',e('Scroll and pegs of a violin','Snäcka och stämskruvar på en fiol'))}
{img(lang,'v-d-bridge.jpg',e('Bridge and strings, close up','Stall och strängar i närbild'))}
{img(lang,'v-d-fholes.jpg',e('F-holes, bridge and tailpiece of a varnished violin','F-hål, stall och stränghållare på en lackad fiol'))}
{img(lang,'v-d-knife.jpg',e('Bridge on the workbench beside a chisel and a file','Stall på arbetsbänken bredvid ett stämjärn och en fil'),style='object-position:50% 62%')}
{img(lang,'v-d-back.jpg',e('Maple back of a violin','Lönnbotten på en fiol'))}
{img(lang,'v-d-scrolls.jpg',e('Carved scrolls waiting on a shelf','Skurna snäckor på en hylla'))}
{img(lang,'v-d-ribs.jpg',e('Flamed maple ribs of two violins','Sarger av flammig lönn på två fioler'))}
</div>
</div>
</section>

<section class="sec draw" id="drawings">
{bg(lang,'fholes','right:-260px;bottom:-150px;width:1180px;height:auto;opacity:.18')}
<div class="wrap">
{img(lang,'line-outline.webp',e('Construction drawing of a violin outline with compass arcs and reference points','Konstruktionsritning av en fiols kontur med cirkelbågar och mätpunkter'),'main')}
<div class="stack">
<h2>{e('After the Cremonese masters','Efter mästarna i Cremona')}</h2>
<p>{e('The violins and violas follow Guarneri and Stradivari. The cellos follow Matteo Goffriller.','Fiolerna och altfiolerna följer Guarneri och Stradivari. Cellona följer Matteo Goffriller.')}</p>
{img(lang,'v-fhole.jpg',e('F-hole cut in an unvarnished spruce top','F-hål skuret i ett olackat granlock'),style='width:100%;height:320px;object-fit:cover;margin-top:14px')}
</div>
</div>
</section>

<section id="instruments" class="papper">
<div class="row-film"><video src="{r}assets/video/verde-row.mp4?v=2" poster="{r}assets/video/verde-row.jpg?v=2" autoplay muted loop playsinline preload="auto" aria-label="{e('Violins hanging in a row in the workshop','Fioler på rad i verkstaden')}"></video></div>
<div class="sec" style="padding:84px 0 110px;position:relative">
{bg(lang,'scroll','right:-40px;top:-70px;height:880px;opacity:.2')}
<div class="wrap try">
<h2>{e('Try one for a week or two before you decide','Prova i en vecka eller två innan du bestämmer dig')}</h2>
<div class="stack">
<p>{e('There are usually finished instruments in the workshop. A commission takes three to seven months. You pay when you have decided, not when you order.','Det brukar finnas färdiga instrument i verkstaden. En beställning tar tre till sju månader. Du betalar när du har bestämt dig, inte när du beställer.')}</p>
<div class="links"><a class="btn" href="instrumentsales.html">{e('Violins, violas and cellos','Fioler, altfioler och celli')}</a><a class="btn" href="bows.html">{e('Bows','Stråkar')}</a></div>
</div>
</div>
</div>
</section>

<section class="sec lack" id="repair">
{mark('right:-210px;top:50%;width:820px;height:820px;transform:translateY(-50%);opacity:.06')}
<div class="wrap half">
{img(lang,'v-bridge-stamped.jpg',e('Bridge stamped Mikael Karpaty on the workbench','Stall med stämpeln Mikael Karpaty på arbetsbänken'))}
<div class="stack">
<h2>{e('If a repair would cost more than the instrument is worth, Mikael will tell you','Om en reparation kostar mer än instrumentet är värt säger Mikael det')}</h2>
{price(PRICES[lang])}
<p>{e('Urgent work comes first. If you have a concert tonight, call.','Akuta jobb går före. Har du konsert i kväll, ring.')}</p>
<p><a href="service.html">{e('What Mikael repairs','Vad Mikael reparerar')}</a></p>
</div>
</div>
</section>

<section class="sec green" id="maker">
{bg(lang,'outline','left:-260px;bottom:-560px;height:1300px;opacity:.13')}
<div class="wrap half">
<div class="stack">
<h2>Mikael Karpati</h2>
<p>{e('Trained with Jan Larsson in Sweden, then in Cremona and Australia. Own workshop in Stockholm since 2002.','Utbildad hos Jan Larsson i Sverige, sedan i Cremona och Australien. Egen verkstad i Stockholm sedan 2002.')}</p>
<p><a href="about.html">{e('About Mikael','Mer om Mikael')}</a></p>
</div>
{img(lang,'v-doorway.jpg',e('Mikael Karpati in the workshop doorway with a violin, another hanging on the door frame','Mikael Karpati i verkstadens dörr med en fiol, en annan hänger på dörrkarmen'),'tall')}
</div>
</section>

{visit(lang)}
</main>'''
    shell(lang, 'index', e('Violin Maker in Stockholm, Karpati Violins','Fiolbyggare och violinateljé i Stockholm, Karpati Violins'),
          e('Violins, violas and cellos made in Stockholm\'s Old Town. Try an instrument for one to two weeks. Repairs and bow rehairing.','Fioler, altfioler och celli byggda i Gamla stan. Prova ett instrument i en till två veckor. Reparation och omtagling av stråkar.'),
          b, f'<script type="application/ld+json">\n{SCHEMA}\n</script>\n' if lang == 'en' else '')

PRICES = {'en': [('Bow rehair with cleaning, about 1 hour','SEK&nbsp;1,300'),('Violin service, 2 to 4 hours','SEK&nbsp;1,500–6,000')],
          'sv': [('Omtagling av stråke med rengöring, cirka 1 timme','1&nbsp;300&nbsp;kr'),('Service av fiol, 2 till 4 timmar','1&nbsp;500–6&nbsp;000&nbsp;kr')]}

# ---------------------------------------------------------------- instruments
def instruments(lang):
    e = lambda a, b: pick(lang, a, b); t = L[lang]
    b = head(lang, 'instrumentsales', 'ebony', e('Violins, violas and cellos for sale','Fioler, altfioler och celli till salu'),
      [e('There are usually one or more instruments in the workshop to try. Mikael builds to order, and also without an order.','Det finns oftast ett eller flera instrument i verkstaden att prova. Mikael bygger på beställning, men också utan.')],
      img(lang,'k-cello-body.jpg',e('Mikael Karpati with an unvarnished cello on the workbench, a carved scroll in front of him','Mikael Karpati med en olackad cello på arbetsbänken och en skuren snäcka framför sig'),eager=True,style='object-position:50% 30%'),
      f'<div><a class="btn" href="tel:+46730203806">{t["call"]}</a></div>', bg(lang,'outline','left:-380px;top:120px;height:1100px;transform:rotate(-16deg);opacity:.11'))
    b += f'''
<main>
<section class="sec papper">
{mark('right:-190px;top:-60px;width:680px;height:680px;opacity:.05')}
<div class="wrap duo">
<div class="stack"><h2>{e('New instruments','Nya instrument')}</h2>
{ps(e(['Mikael makes eight to ten violins, four or five violas and two cellos a year. The violins and violas follow Guarneri and Stradivari. The cellos follow Matteo Goffriller.','He buys only wood that is at least fifty years old, chosen for low density. The varnish differs from model to model.'],
      ['Mikael bygger åtta till tio fioler, fyra till fem altfioler och två celli om året. Fiolerna och altfiolerna följer Guarneri och Stradivari. Cellona följer Matteo Goffriller.','Han köper bara trä som är minst femtio år gammalt och väljer det för den låga densiteten. Lacken skiljer sig mellan modellerna.']))}</div>
<div class="stack"><h2>{e('Older master instruments','Äldre mästarinstrument')}</h2>
{ps(e(['Mikael also sells older master instruments at different price levels. Call or write and ask what is in the workshop now.'],['Mikael säljer även äldre mästarinstrument i olika prisklasser. Ring eller skriv och fråga vad som finns i verkstaden just nu.']))}</div>
</div>
</section>
<div class="strip">{img(lang,'k-row.jpg',e('Violins hanging in a long row','Fioler i en lång rad'))}{img(lang,'k-fholes-pair.jpg',e('F-holes of three varnished violins, close up','F-hål på tre lackade fioler, i närbild'))}{img(lang,'k-scroll-side.jpg',e('Carved cello scroll beside an unvarnished cello body','Skuren cellosnäcka bredvid en olackad cellokropp'))}</div>
<section class="sec green">
{bg(lang,'scroll','right:-60px;bottom:-160px;height:900px;opacity:.12')}
<div class="wrap">
{rows(e([('Trying an instrument',['You can borrow an instrument for one to two weeks before you decide.']),
 ('Ordering an instrument',['Many who order have played an instrument that belongs to someone they know and want the same model. A commission takes three to seven months.']),
 ('Price and payment',['Prices are on request. You pay when you have decided, not when you order.']),
 ('Do you rent out instruments?',['No. Instruments are for sale only.'])],
 [('Prova ett instrument',['Du får låna ett instrument i en till två veckor innan du bestämmer dig.']),
 ('Beställa ett instrument',['Många som beställer har provat ett instrument hos någon de känner och vill ha samma modell. En beställning tar tre till sju månader.']),
 ('Pris och betalning',['Pris på förfrågan. Du betalar när du har bestämt dig, inte när du beställer.']),
 ('Hyr ni ut instrument?',['Nej, instrumenten är bara till salu.'])]))}
</div>
</section>
<section class="sec papper" aria-label="{e('Reviews','Recensioner')}">
<div class="wrap duo quotes">
{e(quote('I have played one of his instruments since 2016 and have always been very satisfied. Excellent service, and a genuinely nice person.','Axel Borgqvist')+quote('Since 2013 I have played a Karpati violin. Craftsmanship, attention to detail, and instruments of the highest quality — you are in safe hands.','Yngve Hilding'),
   quote('Jag har spelat på en av Mikaels egna fioler i snart 1 år och är supernöjd. […] Min fiol har en väldigt varm och klar klang.','Kaspian Thomsson','sv')+quote('Mikael Karpati har byggt min underbara viola som jag är mer än nöjd med. Klangen har utvecklats så fint vilket många har påpekat.','Anna Bogren','sv'))}
</div>
</section>
{visit(lang)}
</main>'''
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
{ps([e('Also sold in the workshop.','Finns också i verkstaden.')])}</div>
{img(lang,'k-row.jpg',e('Violins hanging in a long row','Fioler i en lång rad'))}
</div>
</section>
<section class="sec lack">
{bg(lang,'outline','right:-300px;top:-260px;height:1150px;transform:rotate(18deg);opacity:.13')}
<div class="wrap duo">
<div class="stack"><h2>{e('Bow rehair','Omtagling av stråke')}</h2>
{ps(e(['A rehair with cleaning takes about one hour and costs SEK 1,300. Mikael also repairs bows.'],['Behöver stråken nytt tagel? Omtagling med rengöring tar cirka en timme och kostar 1&nbsp;300 kr. Mikael reparerar också stråkar.']))}</div>
{quote('I have had my bow rehaired at many ateliers and I must say this is the most detailed, perfectly made and with extra care.','Daniel Wikslund',e(None,'en'),'lead')}
</div>
</section>
{visit(lang)}
</main>'''
    shell(lang,'bows',e('French Violin, Viola and Cello Bows, Stockholm','Fiolstråkar och byte av tagel i Stockholm'),
      e('Master bows, most of them French. Borrow a bow for one to two weeks. Bow rehair with cleaning SEK 1,300, about one hour.','Mästarstråkar för fiol, altfiol och cello, de flesta franska. Låna hem i en till två veckor. Omtagling med rengöring 1 300 kr.'),b)

# ---------------------------------------------------------------- repair
def service(lang):
    e = lambda a, b: pick(lang, a, b); t = L[lang]
    ul = lambda x: '<ul>' + ''.join(f'<li>{i}</li>' for i in x) + '</ul>'
    b = head(lang,'service','lack',e('Violin, viola and cello repair in Stockholm','Reparation av fiol, altfiol och cello i Stockholm'),
      [e('Mikael takes on most repairs, from a new bridge to a cracked top.','Mikael reparerar och renoverar fioler, altfioler och celli. Han tar emot de flesta arbeten, från ett nytt stall till ett sprucket lock.')],
      img(lang,'v-bridge-stamped.jpg',e('Bridge stamped Mikael Karpaty on the workbench','Stall med stämpeln Mikael Karpaty på arbetsbänken'),eager=True),
      price(PRICES[lang]) + f'<div><a class="btn" href="tel:+46730203806">{t["call"]}</a></div>', mark('left:-240px;top:200px;width:760px;height:760px;opacity:.05'))
    b += f'''
<main>
<section class="sec papper">
{bg(lang,'scroll','right:-60px;top:-40px;height:820px;opacity:.12')}
<div class="wrap duo">
<div class="stack"><h2>{e('Common work','Vanliga arbeten')}</h2>{ul(e(['Planing the fingerboard','New soundpost or bridge','Peg adjustment','Cleaning','Tonal adjustment','Regluing open seams between ribs and top','Bow rehair and bow repair'],['Hyvling av greppbrädan','Ny ljudpinne eller nytt stall','Justering av stämskruvar','Rengöring','Klangjustering','Limning av öppningar mellan sarg och lock','Omtagling och reparation av stråkar']))}</div>
<div class="stack"><h2>{e('Larger work','Större arbeten')}</h2>{ul(e(['Cracks','Neck resets','Soundpost patches'],['Sprickor','Omsättning av hals','Ljudpinnefoder']))}
<h2 style="padding-top:34px">{e('Waiting time','Väntetid')}</h2>
{ps([e('The waiting time is between one day and a few weeks. Urgent work comes first. If you need the instrument for a concert the same day, call.','Väntetiden är mellan en dag och några veckor. Akuta jobb går före. Behöver du instrumentet till en konsert samma dag, ring.')])}</div>
</div>
</section>
<section class="sec ebony">
{bg(lang,'fholes','left:-200px;bottom:-220px;width:1100px;height:auto;opacity:.12')}
<div class="wrap half">
{img(lang,'v-d-knife.jpg',e('Bridge on the workbench beside a chisel and a file','Stall på arbetsbänken bredvid ett stämjärn och en fil'))}
<div class="stack"><h2>{e('When a repair is not worth it','När en reparation inte lönar sig')}</h2>
{ps([e('If a repair would cost much more than the instrument is worth, Mikael says so. Sometimes it is better to buy another instrument, new or used.','Om en reparation kostar mycket mer än instrumentet är värt säger Mikael det. Ibland är det bättre att köpa ett annat instrument, nytt eller begagnat.')])}
{e('<div style="padding-top:26px">'+quote('Crack in my Italian violin was repaired with great skill and compassion and interst to preserve the originality of the instrument.','Jan Huggare')+'</div>','')}</div>
</div>
</section>
{visit(lang)}
</main>'''
    shell(lang,'service',e('Violin Repair and Bow Rehair in Stockholm','Fiolreparation och omtagling av stråke i Stockholm'),
      e('Repair of violins, violas, cellos and bows in the Old Town. Bow rehair SEK 1,300. Violin service SEK 1,500–6,000. Urgent work comes first.','Reparation av fiol, altfiol, cello och stråke i Gamla stan. Omtagling 1 300 kr. Service av fiol 1 500–6 000 kr. Akuta jobb går före.'),b)

# ---------------------------------------------------------------- about
def about(lang):
    e = lambda a, b: pick(lang, a, b)
    b = head(lang,'about','ebony',e('Mikael Karpati, violin maker in Stockholm since 2002','Mikael Karpati, fiolbyggare i Stockholm sedan 2002'),
      e(['Mikael began in 1995 with the violin maker Jan Larsson in Sweden and stayed for three years. In 1998 he worked in Cremona under Giorgio Grisales and Edgar Russ. From 1999 to 2001 he worked in Australia with John Simmers.','In 2000 he received a prize from the Royal Swedish Academy of Music. He opened his own workshop in 2002.'],
        ['Mikael började 1995 hos fiolbyggaren Jan Larsson i Sverige och stannade i tre år. 1998 arbetade han i Cremona hos Giorgio Grisales och Edgar Russ. Mellan 1999 och 2001 arbetade han i Australien hos John Simmers.','År 2000 fick han pris från Kungliga Musikaliska Akademien. Han öppnade egen verkstad 2002.']),
      img(lang,'k-cello-portrait.jpg',e('Mikael Karpati beside an unvarnished cello, violins on the wall behind him','Mikael Karpati bredvid en olackad cello, med fioler på väggen bakom'),eager=True,style='object-position:50% 40%'),
      '', bg(lang,'outline','left:-420px;top:60px;height:1200px;transform:rotate(-14deg);opacity:.11'))
    b += f'''
<main>
<section class="sec papper">
{mark('right:-190px;top:-40px;width:720px;height:720px;opacity:.05')}
<div class="wrap listen">
{e('<h2>What he listens for</h2><blockquote class="big">“How far it carries in the hall, evenness across the range, the overtones. That’s what I listen for.”</blockquote>','<h2>Vad han lyssnar efter</h2><p class="big">Hur långt instrumentet bär ut i salen, om ljudet är jämnt och hur övertonerna låter.</p>')}
{ps([e('A new instrument should feel played in from the start. Mikael puts that down largely to the wood, and he takes his time choosing it.','Ett nytt instrument ska kännas inspelat från början. Det beror till stor del på träet, säger Mikael, och han tar tid på sig att välja det.')])}
</div>
</section>
<section class="sec green">
{bg(lang,'fholes','right:-260px;bottom:-190px;width:1150px;height:auto;opacity:.15')}
<div class="wrap half">
{img(lang,'k-plane.jpg',e('Small brass plane on a spruce top, beside the purfling','Liten mässingshyvel på ett granlock, bredvid inläggningen'),'square')}
<div class="stack"><h2>{e('Wood and varnish','Trä och lack')}</h2>
{ps(e(['The spruce comes from the Alps, the maple from Bosnia and Transylvania. It is between fifty and a hundred and fifty years old.','Before varnishing, the wood is treated with mineral salts. Mikael makes most of his varnish himself, from cold-pressed linseed oil and natural tree resins. He follows the way Stradivari worked in eighteenth-century Cremona.'],
 ['Granen kommer från Alperna, lönnen från Bosnien och Transsylvanien. Träet är mellan femtio och hundrafemtio år gammalt.','Före lackningen behandlas det med mineralsalter. Mikael gör det mesta av lacken själv, av kallpressad linolja och naturliga hartser. Han följer Stradivaris sätt att arbeta i 1700-talets Cremona.']))}</div>
</div>
</section>
<section class="sec ebony">
<div class="wrap half">
<div class="stack"><h2>{e('The workshop','Verkstaden')}</h2>
{ps([e('Mikael usually works alone. The workshop is on Bollhusgränd in the Old Town, near the Royal Palace.','Mikael arbetar oftast ensam. Verkstaden ligger på Bollhusgränd i Gamla stan, nära Slottet.')])}</div>
{img(lang,'v-doorway.jpg',e('Mikael Karpati in the workshop doorway with a violin','Mikael Karpati i verkstadens dörr med en fiol'),'tall')}
</div>
</section>
{visit(lang)}
</main>'''
    shell(lang,'about',e('Mikael Karpati, Violin Maker Trained in Cremona','Mikael Karpati, fiolbyggare utbildad i Cremona'),
      e('Trained with Jan Larsson in Sweden and in Cremona with Giorgio Grisales and Edgar Russ. Own workshop in Stockholm since 2002.','Utbildad hos Jan Larsson i Sverige och i Cremona hos Giorgio Grisales och Edgar Russ. Egen verkstad i Stockholm sedan 2002.'),b)

# ---------------------------------------------------------------- gallery
def gallery(lang):
    e = lambda a, b: pick(lang, a, b)
    def grp(cap, cls, items): return f'<figure class="gal {cls}"><div>' + ''.join(img(lang, n, a) for n, a in items) + f'</div><figcaption>{cap}</figcaption></figure>'
    b = f'''<div class="ebony top">
{bar(lang,'gallery')}
<div class="wrap" style="padding-top:64px"><h1>{e('Gallery','Galleri')}</h1></div>
</div>
<main class="ebony">
<div class="wrap gals">
{grp(e('The workshop on Bollhusgränd','Verkstaden på Bollhusgränd'),'g3',[('v-doorway.jpg',e('Mikael Karpati in the workshop doorway with a violin','Mikael Karpati i verkstadens dörr med en fiol')),('v-mikael-violin.jpg',e('Mikael Karpati outside the workshop with a violin','Mikael Karpati utanför verkstaden med en fiol')),('v-front.jpg',e('Front of a violin on the workbench','Framsidan av en fiol på arbetsbänken'))])}
{grp(e('Mikael building a cello, in the earlier workshop on Baggensgatan','Mikael bygger en cello, i den tidigare verkstaden på Baggensgatan'),'g2',[('k-cello-bench.jpg',e('Mikael Karpati leaning over an unvarnished cello body','Mikael Karpati lutad över en olackad cellokropp')),('k-cello-neck.jpg',e('Mikael Karpati holding the neck beside the cello body','Mikael Karpati håller halsen bredvid cellokroppen'))])}
{grp(e('Scroll','Snäcka'),'g3',[('v-scroll.jpg',e('Scroll and pegs of a violin seen from behind','Snäcka och stämskruvar på en fiol, bakifrån')),('k-scroll-shavings.jpg',e('Carved cello scroll among wood shavings','Skuren cellosnäcka bland hyvelspån')),('v-d-scrolls.jpg',e('Carved scrolls on a shelf','Skurna snäckor på en hylla'))])}
{grp(e('F-hole','F-hål'),'g2 flip',[('v-fhole.jpg',e('F-hole cut in an unvarnished spruce top','F-hål skuret i ett olackat granlock')),('k-fholes-pair.jpg',e('F-holes of three varnished violins','F-hål på tre lackade fioler'))])}
{grp(e('Bridge','Stall'),'g2',[('v-bridge-stamped.jpg',e('Bridge stamped Mikael Karpaty','Stall med stämpeln Mikael Karpaty')),('v-d-bridge.jpg',e('Bridge and strings, close up','Stall och strängar i närbild'))])}
</div>
</main>'''
    shell(lang,'gallery',e('Gallery, Karpati Violins in Stockholm','Galleri, Karpati Violins i Stockholm'),
      e('Photos from the workshop on Bollhusgränd in Stockholm\'s Old Town, and of a cello being built.','Bilder från verkstaden på Bollhusgränd i Gamla stan, och från ett cellobygge.'),b)

# ---------------------------------------------------------------- contact
def contact(lang):
    e = lambda a, b: pick(lang, a, b); t = L[lang]
    b = head(lang,'contact','green',e('Visit the workshop','Besök verkstaden'),
      [e('Visits are by appointment. Call or write first, Monday to Friday, 9 to 17.','Besök sker efter överenskommelse. Ring eller skriv först, måndag till fredag, 9 till 17.')],
      img(lang,'v-street.jpg?v=2',e('The workshop on Bollhusgränd, with Mikael Karpati in the doorway','Verkstaden på Bollhusgränd, med Mikael Karpati i dörren'),eager=True,style='object-position:60% 62%'),
      f'''<address><span>Bollhusgränd 3C, 111 31 Stockholm</span><span>{TEL % t['phone']}</span><span>{MAIL}</span></address>
<p>{e('The workshop is in the Old Town, near the Royal Palace. The nearest metro station is Gamla stan. If you need an instrument repaired for a concert the same day, call.','Violinateljén ligger i Gamla stan, nära Slottet. Närmaste tunnelbana är Gamla stan. Behöver du ett instrument lagat till en konsert samma dag, ring.')}</p>
<div class="links"><a class="btn" href="tel:+46730203806">{t['call']}</a><a class="btn ghost" href="{MAP}">{t['find']}</a></div>''', mark('left:-240px;bottom:-300px;width:820px;height:820px;opacity:.05'))
    b = b.replace('class="green top"','class="green top full"').replace('<div class="wrap head">','<main class="wrap head">')
    b = b[::-1].replace('</div>\n</div>'[::-1], '</main>\n</div>'[::-1], 1)[::-1]
    shell(lang,'contact',e('Contact Karpati Violins, Old Town, Stockholm','Kontakta Karpati Violins i Gamla stan'),
      e('Bollhusgränd 3C, Stockholm. Monday to Friday, 9 to 17, by appointment. Call +46 73-020 38 06.','Bollhusgränd 3C, Stockholm. Måndag till fredag, 9 till 17, efter överenskommelse. Ring 073-020 38 06.'),b)

for lang in ('en', 'sv'):
    for f in (home, instruments, bows, service, about, gallery, contact): f(lang)
print('built', len(PAGES) * 2, 'pages')
