import Reveal from "reveal.js";
import "reveal.js/reveal.css";
import "reveal.js/theme/white.css";
import "reveal.js/plugin/highlight/monokai.css";
import "katex/dist/katex.min.css";
import "../css/theme.css";
import "../css/layout.css";
import "../css/animations.css";

import titleSlide from "../slides/title.html?raw";
import baDeck from "../slides/ba-deck.html?raw";
import { revealPlugins } from "./plugins.js";
import { applyTemplateChrome, renderSlides } from "./utils.js";

const slides = [titleSlide, baDeck];

const slideContainer = document.querySelector("#slides");

configureScreenshotExportMode();
renderSlides(slideContainer, slides);
applyAssetBase(slideContainer);
moveSlideBefore(
    slideContainer,
    "Verlauf der Präsentation",
    "Ausgangspunkt Scholl - Ähnlichkeitswerte"
);
// Diese ehemaligen Hauptfolien sollen ebenfalls Backups sein
moveSlideToBackup(
    slideContainer,
    "Problemerklärung II - Warum Gruppierung nicht beliebig ist",
    "Ausblick"
);
moveSlideToBackup(
    slideContainer,
    "Überblick Lösungspipeline und Variantenbildung",
    "Ausblick"
);
moveSlideToBackup(
    slideContainer,
    "Bounding Box als Lösung für Bauraum / Positionsintervalle",
    "Ausblick"
);

// ALLE Backup-Folien unter der Danke-Folie sammeln -> im Hauptdurchlauf tauchen keine Backups auf
collectBackupsUnder(slideContainer, "Vielen Dank");

configureSlidesForExport(slideContainer);
applyTemplateChrome(slideContainer);

const deckSize = {
    width: 1280,
    height: 720
};

function isSpeakerNotesReceiver() {
    return new window.URLSearchParams(window.location.search).has("receiver");
}

function alignDeckToTop() {
    const reveal = document.querySelector(".reveal");
    const deck = document.querySelector(".reveal .slides");

    if (!reveal || !deck) {
        return;
    }

    if (isSpeakerNotesReceiver()) {
        return;
    }

    const scale = Math.min(
        1,
        reveal.clientWidth / deckSize.width,
        reveal.clientHeight / deckSize.height
    );

    // Nur schreiben, wenn sich etwas geändert hat – sonst löst der
    // MutationObserver (Selbstheilung gegen Reveals layout()) eine Endlosschleife aus.
    const desired = {
        width: `${deckSize.width}px`,
        height: `${deckSize.height}px`,
        left: `${(reveal.clientWidth - deckSize.width * scale) / 2}px`,
        top: "0px",
        transform: `scale(${scale})`,
        transformOrigin: "0px 0px"
    };

    Object.entries(desired).forEach(([prop, value]) => {
        if (deck.style[prop] !== value) {
            deck.style[prop] = value;
        }
    });
}

// Reveal ruft intern layout() auf (z. B. wenn iframes/Videos fertig laden) und
// überschreibt dabei unsere Deck-Transform -> Folie "springt" nach oben links.
// Der Observer setzt die Ausrichtung sofort wieder zurück.
function keepDeckAligned() {
    const deck = document.querySelector(".reveal .slides");

    if (!deck || !window.MutationObserver || isSpeakerNotesReceiver()) {
        return;
    }

    new window.MutationObserver(scheduleDeckAlignment).observe(deck, {
        attributes: true,
        attributeFilter: ["style"]
    });
}

function scheduleDeckAlignment() {
    requestAnimationFrame(alignDeckToTop);
}

function configureSlidesForExport(container) {
    const params = new window.URLSearchParams(window.location.search);

    if (!params.has("main-pdf")) {
        return;
    }

    container.querySelectorAll(".ba-backup").forEach((slide) => {
        slide.dataset.visibility = "hidden";
    });
}

function configureScreenshotExportMode() {
    const params = new window.URLSearchParams(window.location.search);

    if (params.has("screenshot-export")) {
        document.documentElement.classList.add("screenshot-export");
    }
}

function moveSlideBefore(container, slideTitle, beforeTitle) {
    const slide = container.querySelector(`[data-title="${slideTitle}"]`);
    const beforeSlide = container.querySelector(`[data-title="${beforeTitle}"]`);

    if (!slide || !beforeSlide || slide === beforeSlide) {
        return;
    }

    container.insertBefore(slide, beforeSlide);
}

function moveSlideToBackup(container, slideTitle, mainTitle) {
    const slide = container.querySelector(`[data-title="${slideTitle}"]`);
    const mainSlide = container.querySelector(`[data-title="${mainTitle}"]`);

    if (!slide || !mainSlide || slide === mainSlide) {
        return;
    }

    const mainParent = mainSlide.parentElement;
    const isVerticalStack =
        mainParent?.parentElement === container && mainParent.children.length > 1;

    let stack = mainParent;

    if (!isVerticalStack) {
        stack = document.createElement("section");
        container.insertBefore(stack, mainSlide);
        stack.appendChild(mainSlide);
    }

    slide.classList.add("ba-backup");
    if (!slide.dataset.title.startsWith("Backup - ")) {
        slide.dataset.title = `Backup - ${slide.dataset.title}`;
    }

    stack.appendChild(slide);
}

function collectBackupsUnder(container, mainTitle) {
    const main = container.querySelector(`[data-title="${mainTitle}"]`);

    if (!main) {
        return;
    }

    let stack = main.parentElement;

    if (stack === container) {
        stack = document.createElement("section");
        container.insertBefore(stack, main);
        stack.appendChild(main);
    }

    // alle Backup-Folien (egal wo) unter die Zielfolie hängen
    [...container.querySelectorAll("section.ba-backup")].forEach((backup) => {
        if (backup.parentElement !== stack) {
            stack.appendChild(backup);
        }
    });

    // leere Stack-Wrapper entfernen, damit keine leeren Folien im Ablauf bleiben
    [...container.querySelectorAll(":scope > section")].forEach((section) => {
        if (section.children.length === 0) {
            section.remove();
        }
    });
}

// Passt roh eingefügte "/assets/..."-Pfade an die Vite-base an (z. B. "/repo/" bei GitHub Pages)
function applyAssetBase(container) {
    const base = import.meta.env.BASE_URL.replace(/\/$/, "");
    if (!base) {
        return;
    }
    container
        .querySelectorAll('[src^="/assets/"], [href^="/assets/"], [data-src^="/assets/"]')
        .forEach((el) => {
            const attr = el.hasAttribute("src")
                ? "src"
                : el.hasAttribute("data-src")
                  ? "data-src"
                  : "href";
            el.setAttribute(attr, base + el.getAttribute(attr));
        });
}

Reveal.initialize({
    width: deckSize.width,
    height: deckSize.height,
    margin: 0,
    hash: true,
    controls: false,
    progress: false,
    center: false,
    slideNumber: false,
    pdfSeparateFragments: false,
    transition: "slide",
    backgroundTransition: "fade",
    plugins: revealPlugins,
    katex: {
        trust: true
    }
});

Reveal.on("ready", () => {
    scheduleDeckAlignment();
    keepDeckAligned();
});
Reveal.on("resize", scheduleDeckAlignment);
Reveal.on("slidechanged", scheduleDeckAlignment);
window.addEventListener("resize", scheduleDeckAlignment);
scheduleDeckAlignment();
