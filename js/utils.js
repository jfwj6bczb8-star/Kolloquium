export function renderSlides(slideContainer, slideMarkup) {
    slideContainer.innerHTML = slideMarkup.join("\n");
}

export function getCurrentYear() {
    return new Date().getFullYear();
}

const templateMeta = {
    footerText: "Jan Michael Hendriks | Bachelorarbeit",
    chairLines: [
        "Lehrstuhl für Software Engineering i3",
        "RWTH Aachen University",
        "Studentischer Vortrag"
    ]
};

export function applyTemplateChrome(slideContainer) {
    const horizontalSections = [...slideContainer.querySelectorAll(":scope > section")];

    horizontalSections.forEach((section, index) => {
        const templateSlides = section.classList.contains("template-slide")
            ? [section]
            : [...section.querySelectorAll("section.template-slide")];

        templateSlides.forEach((templateSlide) => {
            const slideNumber = String(index + 1);
            const title = templateSlide.dataset.title ?? "";
            const phase = Number(templateSlide.dataset.phase);

            templateSlide.insertAdjacentHTML("afterbegin", createHeader(title));

            if (phase >= 1 && phase <= phaseSteps.length) {
                templateSlide.insertAdjacentHTML("afterbegin", createProgressBar(phase));
            }

            templateSlide.insertAdjacentHTML("beforeend", createFooter(slideNumber));
        });
    });
}

const phaseSteps = [
    "Kontext",
    "Problem",
    "Abstrahieren",
    "Modellieren",
    "Implementieren",
    "Auswerten"
];

function createProgressBar(activePhase) {
    const steps = phaseSteps
        .map((label, i) => {
            const stateClass = i + 1 === activePhase ? "ba-progress-step active" : "ba-progress-step";
            return `<span class="${stateClass}">${escapeHtml(label)}</span>`;
        })
        .join("");

    return `<div class="ba-progress" aria-hidden="true">${steps}</div>`;
}

function createHeader(title) {
    return [
        '<div class="template-header">',
        `<div class="template-slide-title">${escapeHtml(title)}</div>`,
        '<div class="template-line template-line-top-primary"></div>',
        '<div class="template-line template-line-top-secondary"></div>',
        "</div>"
    ].join("");
}

function createFooter(slideNumber) {
    const [chair, university, talkType] = templateMeta.chairLines;

    return [
        '<div class="template-footer" aria-hidden="true">',
        '<div class="template-line template-line-bottom-primary"></div>',
        '<div class="template-line template-line-bottom-secondary"></div>',
        '<div class="template-line template-line-footer-primary"></div>',
        '<div class="template-line template-line-footer-secondary"></div>',
        `<div class="template-page-number">${escapeHtml(slideNumber)}</div>`,
        `<div class="template-footer-text">${escapeHtml(templateMeta.footerText)}</div>`,
        '<div class="template-chair">',
        `<div>${escapeHtml(chair)}</div>`,
        `<div>${escapeHtml(university)}</div>`,
        `<strong>${escapeHtml(talkType)}</strong>`,
        "</div>",
        "</div>"
    ].join("");
}

function escapeHtml(value) {
    const replacements = {
        "&": "&amp;",
        "<": "&lt;",
        ">": "&gt;",
        '"': "&quot;",
        "'": "&#39;"
    };

    return String(value).replace(/[&<>"']/g, (char) => replacements[char]);
}
