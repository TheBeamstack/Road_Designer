// SPDX-License-Identifier: LicenseRef-BCL-1.1
// SPDX-FileCopyrightText: 2026 Beamstack <https://beam-stack.com>
// UI strings, English (docs/INVARIANTS.md §16.1). `{name}` placeholders are filled by useT().

export const en = {
  "lang.toggle": "Interface language",
  "lang.en": "EN",
  "lang.fr": "FR",

  "header.title": "Road Designer",
  "header.version": "V 1.0",
  "header.tagline":
    "Generates BET deliverables (DXF + XLSX + PDF) from an alignment file and a terrain model. REFT standards (Morocco). Every annotation on the drawings is in French.",

  "app.submitFailed": "The form could not be sent.",

  // Design form. French drawing terms (déblai, remblai, ligne rouge, cartouche, …) stay as the
  // engine's labels, in parentheses (§11).
  "form.stepsLabel": "Form steps",
  "form.step1": "Input data",
  "form.step2": "Geometry & REFT",
  "form.step3": "Section & layout",
  "form.step4": "Title block",

  "form.inputs.title": "Horizontal alignment and terrain",
  "form.axe.label": "Horizontal alignment (axe en plan)",
  "form.source.sample": "Bundled sample",
  "form.axe.upload": "Upload a TXT or LandXML",
  "form.axe.sampleNote": "Uses sample_axe.txt shipped with the repository.",
  "form.source.download": "Download the sample ↓",
  "form.axe.format":
    "Format: PK0 X0 Y0, then D (straight) / C (curve, with XC/YC/R) / K (clothoïde) blocks, or a LandXML 1.2 alignment (.xml). See docs/INPUT_FORMAT.md in the repository.",
  "form.terrain.label": "Terrain (MNT)",
  "form.terrain.upload": "Upload an X,Y,Z CSV",
  "form.terrain.synthetic": "Generate synthetic",
  "form.terrain.syntheticNote":
    "A plausible terrain model will be generated on the server around the alignment (default parameters).",
  "form.terrain.sampleNote": "Uses sample_terrain.csv shipped with the repository.",

  "form.geometry.title": "REFT category and horizontal geometry",
  "form.category.label": "Road category",
  "form.category.CAT_1": "CAT 1 — 80-100 km/h",
  "form.category.CAT_2": "CAT 2 — 60-80 km/h",
  "form.category.CAT_3": "CAT 3 — 40-60 km/h",
  "form.roadWidth.label": "Carriageway width (chaussée) [m]",
  "form.roadWidth.hint": "Used for the plan edges, the cross-sections and the earthworks.",
  "form.sampling.label": "Sampling step [m]",
  "form.rPlanMin.label": "Minimum horizontal radius [m]",
  "form.rPlanMin.hint": "Each plan arc below this radius adds a warning.",
  "form.clothoidMode.label": "Transition curves (clothoïdes)",
  "form.clothoidMode.file": "As in the axis file",
  "form.clothoidMode.compute": "Computed from the category",
  "form.clothoidLMin.label": "Minimum clothoïde length [m]",
  "form.deversMax.label": "Maximum superelevation (dévers) [%]",
  "form.rDeversMin.label": "Radius below which the outside rises [m]",
  "form.rNonDeverse.label": "Radius from which the crown is kept [m]",
  "form.rNonDeverse.hint": "Between the two radii the carriageway is one plane falling towards the inside.",

  "form.vertical.title": "Vertical alignment (ligne rouge) — REFT minima",
  "form.rSummit.label": "Minimum crest radius (sommet) [m]",
  "form.rSag.label": "Minimum sag radius (cuvette) [m]",
  "form.maxRadius.label": "Radius cap [m]",
  "form.maxPente.label": "Maximum grade [%]",
  "form.minTangent.label": "Minimum length between PVIs [m]",
  "form.minStraight.label": "Minimum straight tangent [m]",
  "form.minStraight.hint":
    "Straight distance between the end of one vertical curve and the start of the next.",
  "form.maxGradeChange.label": "PVI creation threshold [fraction]",
  "form.band.label": "Vertical optimisation band",
  "form.band.hint": "Fraction of the TN range within which SLSQP may move each PVI.",
  "form.dArret.label": "Stopping sight distance (distance d'arrêt) [m]",
  "form.dArret.hint": "Each stretch of the ligne rouge seeing less than this distance adds a warning.",
  "form.hOeil.label": "Driver eye height [m]",
  "form.hObstacle.label": "Obstacle height [m]",

  "form.section.title": "Typical section / earthworks (cubatures)",
  "form.crownSlope.label": "Normal crossfall (dévers) [%]",
  "form.accotementWidth.label": "Shoulder width (accotement) [m]",
  "form.accotementSlope.label": "Shoulder slope (accotement) [%]",
  "form.ditchDepth.label": "Ditch depth (fossé) [m]",
  "form.ditchWidth.label": "Ditch width (fossé) [m]",
  "form.talusDeblai.label": "Cut slope (talus déblai) H/V",
  "form.talusRemblai.label": "Fill slope (talus remblai) H/V",
  "form.ptStep.label": "Cross-sections: every N profiles",
  "form.ptExtent.label": "Cross-section extent ± [m] (0 = auto)",
  "form.ptExtent.hint": "Default = 1.5 × carriageway width per side.",

  "form.layout.title": "Layout / PDF",
  "form.sheetLength.label": "Length per A1 sheet [m]",
  "form.hScale.label": "DXF H scale",
  "form.vScale.label": "DXF V scale (exaggeration)",
  "form.dpi.label": "PDF DPI",
  "form.planH.label": "Plan PDF — H scale 1/N (0 = auto)",
  "form.planV.label": "Plan PDF — V scale 1/N (0 = auto)",
  "form.ptH.label": "Cross-section PDF — H scale 1/N (0 = auto)",
  "form.ptV.label": "Cross-section PDF — V scale 1/N (0 = auto)",
  "form.ptV.hint": "Default H 1:100 / V 1:25 on A4 portrait, adjusted automatically if too tall.",

  "form.cartouche.title": "Title block (cartouche)",
  "form.company.label": "Company name",
  "form.company.hint": "Shown large at the top of every PDF page.",
  "form.company.error": "Required to generate the PDFs.",
  "form.projet.label": "Project",
  "form.maitreOuvrage.label": "Client (maître d'ouvrage)",
  "form.bet.label": "BET",
  "form.designer.label": "Designer",
  "form.planN.label": "Drawing no.",
  "form.indice.label": "Revision (indice)",
  "form.date.label": "Date",
  "form.echelleH.label": "H scale",
  "form.echelleV.label": "V scale",

  "form.prev": "← Previous",
  "form.next": "Next →",
  "form.generate": "Generate",
  "form.generating": "Generating…",
  "form.loadingSamples": "Loading the samples…",
  "form.missing.company": "company name (step 4)",
  "form.missing.axe": "alignment file (step 1)",
  "form.missing.terrain": "terrain CSV (step 1)",
  "form.missing": "Fill in: {items}.",
  "form.sampleError.title": "The sample could not be loaded",
  "form.sampleError.fallback": "The sample file could not be loaded.",

  "job.empty":
    "Fill in the form, then click “{generate}” to start a run — the job status and the downloads will appear here.",
  "job.queued": "Queued…",
  "job.running": "Running (ligne rouge, earthworks, DXF, PDF)…",
  "job.done": "Done",
  "job.error": "Error",
  "job.stage": "{stage}{counter}…",
  "job.pageCounter": " — page {page} / {pages}",
  "job.download.dxf": "DXF",
  "job.download.xlsx": "XLSX",
  "job.download.pdfPlan": "Plan PDF",
  "job.download.pdfPt": "Cross-sections PDF",
  "job.warnings": "{count} REFT warning(s)",

  "preview.unavailable": "Preview unavailable: {error}",
  "preview.loading": "Loading the preview…",
  "preview.title": "Interactive preview",
  "preview.tab.profile": "Long profile (profil en long)",
  "preview.tab.bruckner": "Mass haul (Bruckner)",
  "preview.tab.plan": "Plan (tracé en plan)",
  "preview.noteLead": "Simplified preview",
  "preview.noteBody":
    " — useful for a quick check, but neither dimensioned nor to scale. For the final documents, refer to the downloaded",
  "preview.fileDxf": "DXF",
  "preview.filePdf": "PDF",
  "preview.noteAnd": "and",
  "preview.noteEnd": "files.",
  "preview.series.tn": "Ground (TN)",
  "preview.series.projet": "Design (projet)",
  "preview.series.bruckner": "M(PK)",
  "preview.series.axis": "Centreline",
  "preview.series.edgeLeft": "Left edge",
  "preview.series.edgeRight": "Right edge",
  "preview.axis.pk": "PK (m)",
  "preview.axis.elevation": "Elevation (m)",
  "preview.axis.bruckner": "M(PK) [m³]",
  "preview.axis.x": "X",
  "preview.axis.y": "Y",

  "chart.hint": "Wheel = zoom · drag = pan",
  "chart.reset": "Reset view",

  "contact.aboutKicker": "About BeamStack",
  "contact.aboutTitle": "Software for your trade to build?",
  "contact.aboutBody":
    "BeamStack builds high-end engineering tools that every team can use. Road Designer turns a horizontal alignment and a terrain model into BET deliverables ready for review — one example of a repetitive workflow turned into a trade tool.",
  "contact.newsletter": "Subscribe to the BeamStack newsletter ↗",
  "contact.ideaKicker": "A software idea?",
  "contact.ideaTitle": "What do you want to build?",
  "contact.nameLabel": "Name / organisation",
  "contact.emailLabel": "Contact",
  "contact.messageLabel": "The workflow to transform",
  "contact.messagePlaceholder":
    "For example: I enter field data, redo the same calculations, then prepare a report and drawings…",
  "contact.send": "Send",
  "contact.mailSubject": "Software idea — {name}",
  "contact.mailNoName": "no name",
  "contact.mailName": "Name / organisation: {value}",
  "contact.mailContact": "Contact: {value}",

  // Consent banner (§16.2). TO-CONFIRM: wording pending the owner's approval (§16.5).
  "consent.label": "Storage choice",
  "consent.text":
    "With your agreement, this site keeps your interface language and an anonymous count of your visits and generations in this browser only. Nothing is sent to any server, and no cookie is set.",
  "consent.privacy": "Privacy notice",
  "consent.accept": "Accept",
  "consent.refuse": "Refuse",

  // Newsletter ask (§16.4). TO-CONFIRM: wording pending the owner's approval (§16.5).
  "ask.title": "Stay informed",
  "ask.text":
    "You have used Road Designer several times. Subscribe to the BeamStack newsletter to hear about new versions and tools. Your download starts either way.",
  "ask.subscribe": "Subscribe and download",
  "ask.decline": "No thanks, download",
  "ask.close": "Close and download",

  // Privacy notice (§16.5). TO-CONFIRM: wording pending the owner's approval (§16.5).
  "privacy.title": "Privacy notice",
  "privacy.intro":
    "Road Designer sets no cookie and loads no third-party script. With your agreement, it keeps these entries in this browser's local storage:",
  "privacy.consentKey":
    "your storage choice: choice (accepted or refused), version (the version of this notice you answered) and at (when you answered). It is kept even if you refuse, so the question is not asked on every visit.",
  "privacy.langKey": "the interface language you chose (en or fr), kept only if you accepted.",
  "privacy.usageKey":
    "an anonymous count, kept only if you accepted: visits, generations (runs that finished), last_seen (your last page load) and asked (how many times the newsletter invitation was shown).",
  "privacy.local":
    "Nothing in these entries leaves your browser: they are never sent to any server and carry no identifier. Clearing this site's data in your browser removes them.",
  "privacy.uploads":
    "The files you upload (alignment and terrain) are sent to the Road Designer backend to produce your deliverables. They are not kept: they are dropped with their job at the first cleanup after it is 30 minutes old, together with the generated files.",
  "privacy.back": "← Back to Road Designer",

  "footer.privacy": "Privacy notice",
  "footer.verseLabel": "Surah Taha 20:114",
  "footer.verseArabic": "وَقُل رَّبِّ زِدْنِي عِلْمًا",
  "footer.verseTranslation": "“My Lord, increase me in knowledge.” — Surah Taha, 20:114",
  "footer.poweredByLabel": "Powered by Beamstack — opens beam-stack.com in a new tab",
  "footer.poweredBy": "Powered by",
  "footer.beamstack": "Beamstack",
  "footer.version": "Road Designer v{version}",
} as const;

export type MessageKey = keyof typeof en;
