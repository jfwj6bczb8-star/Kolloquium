# Kolloquium

Reveal.js-Projekt für ein wissenschaftliches Kolloquium mit Vite,
Prettier, ESLint und modularen HTML-Folien im Lehrstuhl-Template.

## Start

```bash
npm install
npm run dev
```

## Struktur

- `slides/`: einzelne Folien als HTML-Dateien
- `css/theme.css`: Farben, Schriftarten und Grundstil
- `css/layout.css`: Lehrstuhl-Raster, Header, Footer und Layout-Komponenten
- `css/animations.css`: eigene Animationen
- `js/main.js`: Reveal-Konfiguration
- `js/utils.js`: Rendering und automatische Template-Elemente
- `js/plugins.js`: Reveal-Plugins
- `assets/`: Bilder, Diagramme, Icons und Videos

## Folien schreiben

Titelfolie:

```html
<section class="template-title">...</section>
```

Standardfolie:

```html
<section class="template-slide" data-title="Folientitel">
    <div class="template-content">...</div>
</section>
```

## Präsentation

- Vollbild: `F`
- Sprechernotizen: `S`
- Suche: `Strg + Shift + F`
- PDF-Export: `?print-pdf` an die URL anhängen und über den Browser drucken
