# Karpati Violins — Website 2.0 (preview)

Static preview of the new karpati-violins.com home page in four versions:

- `/nocturne/` — Option B: black, cream, lacquer accent (preferred direction)
- `/salong/` — Option B with black base, oxblood (from the current site) and Old Town green sections
- `/verde/` — British green, Libre Caslon + Cinzel, large crest, image-led with dense craft details and Cremonese-style sketches
- `/bottega/` — classic luthier catalogue: parchment, Garamond, plates, catalogue list, lineage, outline drawing

Nocturne and Salong have a preview panel (bottom right) to switch display font: Bodoni Moda, Libre Caslon Display, Gloock, Cormorant Garamond.

**This is a preview, not the live site.** Every page carries `noindex` and `robots.txt` blocks crawling, so it cannot compete with karpati-violins.com in Google. Remove both, and the preview panel, only when the site goes live on the real domain.

## Structure
```
index.html          chooser
nocturne/index.html theme: nocturne
salong/index.html   theme: salong
assets/site.css     shared styles; themes map four section tones (base, red, green, light)
assets/site.js      reveal-on-scroll + preview font switcher
bottega/index.html  classic version
assets/bottega.css  styles for Bottega
assets/img/         placeholder images captured from the Wix draft (replace with originals)
```

## Publish with GitHub Pages
Settings → Pages → Deploy from a branch → `main` / root. The preview appears at `https://nickmeta.github.io/violinmaker/`.

## Before launch
- Replace images with full-resolution originals; add the films (hero + Played by)
- Remove `noindex`, `robots.txt` block and the `.pv` preview panel
- 301 redirects from old URLs (/welcome, /gallery, /instrumentsales, /service, /contact, /blog)
- Swedish version under `/sv/`
