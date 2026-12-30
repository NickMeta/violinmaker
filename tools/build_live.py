#!/usr/bin/env python3
"""Turns the test site (verde/) into the public site. Run from the repo root after build_verde.py: python3 tools/build_live.py OUT
OUT gets wrangler.jsonc, worker.js and public/. That folder is the content of the branch 'live', which Cloudflare publishes."""
import glob, os, posixpath, re, shutil, sys
from urllib.parse import unquote
OUT = sys.argv[1]; PUB = OUT + '/public'; SITE = 'https://www.karpati-violins.com'; TEST = 'https://nickmeta.github.io/violinmaker'
shutil.rmtree(PUB, ignore_errors=True); os.makedirs(PUB); used = set()
PICS = 'https://karpati-violins.broken-wildflower-0bd9.workers.dev'   # link pictures. AT LAUNCH (when the domain points here): change to SITE
def fix(page):
    base = posixpath.dirname('/verde/' + page)
    def one(u):
        if re.match(r'(#|[a-z]+:|//|data:)', u) or not u: return u
        path, tail = re.match(r'([^?#]*)(.*)', u).groups(); p = posixpath.normpath(posixpath.join(base, unquote(path)))
        if p.startswith('/assets/'):
            assert os.path.isfile(p[1:]), (page, u); used.add(p[8:]); return p + tail
        assert p.startswith('/verde/') and os.path.isfile(p[1:]), (page, u)
        p = p[6:-5]; return ({'/index': '/', '/sv/index': '/sv'}.get(p, p)) + tail
    return one
for f in sorted(glob.glob('verde/**/*.html', recursive=True)):
    page = os.path.relpath(f, 'verde'); one = fix(page); h = open(f).read()
    h = re.sub(r'(\s(?:href|src|poster)=")([^"]*)(")', lambda m: m[1] + one(m[2]) + m[3], h)
    h = re.sub(r'url\((?![\'"]?(?:data:|#))([\'"]?)([^\'")]+)\1\)', lambda m: f'url({m[1]}{one(m[2])}{m[1]})', h)
    if page != '404.html': h = re.sub(r'<!-- PREVIEW BUILD.*?-->\n<meta name="robots"[^>]*>\n', '', h, count=1)
    else: h = re.sub(r'<!-- PREVIEW BUILD.*?-->\n|<link rel="(?:canonical|alternate)"[^>]*>\n', '', h)
    h = h.replace(TEST + '/assets/', PICS + '/assets/')
    used |= {unquote(x) for x in re.findall(r'(?:' + re.escape(SITE) + '|' + re.escape(PICS) + r')/assets/([\w%./-]+\.\w+)', h)}
    assert 'github.io' not in h and (page == '404.html' or 'noindex' not in h), page
    t = PUB + '/' + ('sv.html' if page == 'sv/index.html' else page); os.makedirs(os.path.dirname(t), exist_ok=True); open(t, 'w').write(h)
css = open('assets/verde.css').read(); used |= {'verde.css'} | {re.split('[?#]', u)[0] for u in re.findall(r'url\([\'"]?(?!data:|#)([^\'")]+)', css)}
for u in used:
    t = f'{PUB}/assets/{u}'; os.makedirs(os.path.dirname(t), exist_ok=True); shutil.copy('assets/' + u, t); assert os.path.getsize(t) < 25 * 2**20, u
for n in ('sitemap.xml', 'blog-feed.xml', '_redirects'): shutil.copy('verde/' + n, PUB)
open(PUB + '/robots.txt', 'w').write(f'User-agent: *\nAllow: /\n\nSitemap: {SITE}/sitemap.xml\n')
open(PUB + '/llms.txt', 'w').write(f'''# Karpati Violins

> Mikael Karpati makes violins, violas and cellos and repairs string instruments and bows in Gamla stan, Stockholm. Own workshop since 2002.

Karpati Violins AB, Bollhusgränd 3C, 111 31 Stockholm. Monday to Friday 9 to 17, by appointment. Phone +46 73-020 38 06. E-mail info@karpati-violins.com. Instrument prices on request.

## Pages
- [Instruments]({SITE}/instrumentsales): new and older instruments, trial at home, commissions
- [Bows]({SITE}/bows): bows and rehairing, from SEK 1,300
- [Repair]({SITE}/service): repair and restoration, violin service from SEK 1,500, free assessment in the workshop
- [About Mikael]({SITE}/about)
- [Gallery]({SITE}/gallery)
- [Blog]({SITE}/blog)
- [Contact]({SITE}/contact)
- [Svenska]({SITE}/sv): the same pages in Swedish
''')
open(PUB + '/_headers', 'w').write('''/*
  X-Content-Type-Options: nosniff
  Referrer-Policy: strict-origin-when-cross-origin

/assets/*
  Cache-Control: public, max-age=600

https://:worker.:account.workers.dev/*
  X-Robots-Tag: noindex
''')
open(OUT + '/wrangler.jsonc', 'w').write('''{
  "$schema": "https://unpkg.com/wrangler/config-schema.json",
  "name": "karpati-violins",
  "compatibility_date": "2026-12-01",
  "workers_dev": true,
  "preview_urls": false,
  "main": "./worker.js",
  "assets": {
    "directory": "./public",
    "binding": "ASSETS",
    "run_worker_first": ["/assets/video/*"],
    "html_handling": "auto-trailing-slash",
    "not_found_handling": "404-page"
  }
}
''')
open(OUT + '/worker.js', 'w').write('''// Lets iPhone play the films: Safari asks for a film in parts.
export default {
  async fetch(request, env) {
    const res = await env.ASSETS.fetch(new Request(request.url, { method: "GET" }));
    if (res.status !== 200 || !res.body) return res;
    const buf = await res.arrayBuffer();
    const size = buf.byteLength;
    const headers = new Headers(res.headers);
    headers.set("Accept-Ranges", "bytes");
    const m = /^bytes=(\\d*)-(\\d*)$/.exec(request.headers.get("Range") || "");
    if (!m || (!m[1] && !m[2])) {
      headers.set("Content-Length", String(size));
      return new Response(request.method === "HEAD" ? null : buf, { status: 200, headers });
    }
    const start = m[1] ? Number(m[1]) : Math.max(0, size - Number(m[2]));
    const end = m[1] && m[2] ? Math.min(Number(m[2]), size - 1) : size - 1;
    if (start >= size || start > end) {
      return new Response(null, { status: 416, headers: { "Content-Range": `bytes */${size}` } });
    }
    headers.set("Content-Range", `bytes ${start}-${end}/${size}`);
    headers.set("Content-Length", String(end - start + 1));
    return new Response(request.method === "HEAD" ? null : new Uint8Array(buf, start, end - start + 1), { status: 206, headers });
  },
};
''')
print(len(glob.glob(PUB + '/**/*.html', recursive=True)), 'pages,', len(used), 'files,', sum(os.path.getsize(f'{PUB}/assets/{u}') for u in used) // 10**6, 'MB')
