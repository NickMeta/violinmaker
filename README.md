# Karpati Violins — Website 2.0 (preview)

Static preview of the new karpati-violins.com home page in six versions:

- `/cremona/`: British green, IM Fell English, violin film, construction drawing
- `/ebenholts/`: black, Cinzel + EB Garamond, violin film stays under the page while scrolling
- `/fiollack/`: varnish red, Goudy Bookletter 1911 + Pinyon Script, workshop film made from real photos
- `/nocturne/` — Option B: black, cream, lacquer accent (preferred direction)
- `/atelier/` — built directly on the Brand Identity Kit 2026: papper/ebenholts/fiollack, Cormorant Garamond + Inter, the kit's f-hole mark and rule
- `/verde/`: **chosen direction**. British green, IM Fell English headings, Inter text, construction drawing and logo mark as large backgrounds, real photos and film from the workshop (2026)

Nocturne, Verde and Atelier use the Brand Identity Kit typography (Cormorant Garamond + Inter), the kit's f-hole mark and rule. Colours differ per version.

**This is a preview, not the live site.** Every page carries `noindex` and `robots.txt` blocks crawling, so it cannot compete with karpati-violins.com in Google. Remove both, and the preview panel, only when the site goes live on the real domain.

## Structure
```
index.html          chooser
nocturne/index.html theme: nocturne
assets/site.css     shared styles; themes map four section tones (base, red, green, light)
assets/site.js      reveal-on-scroll + preview font switcher
verde/index.html    Verde version
assets/verde.css    styles for Verde
atelier/index.html  Atelier version
assets/atelier.css  styles for Atelier (kit tokens + two added dark-section tokens)
assets/fonts/       self-hosted fonts for Cremona, Ebenholts and Fiollack (SIL Open Font License)
assets/video/       film loops and still images
assets/img/         placeholder images captured from the Wix draft (replace with originals)
```

## Publish with GitHub Pages
Settings → Pages → Deploy from a branch → `main` / root. The preview appears at `https://nickmeta.github.io/violinmaker/`.

## Before launch
- Confirm who owns the construction drawing (`sketch-outline.jpg`)
- Replace the violin film with real footage
- Replace images with full-resolution originals; add the films (hero + Played by)
- Remove `noindex`, `robots.txt` block and the `.pv` preview panel
- 301 redirects from old URLs (/welcome, /gallery, /instrumentsales, /service, /contact, /blog)
- Swedish version under `/sv/`
