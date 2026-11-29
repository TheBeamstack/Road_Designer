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
  "form.axe.upload": "Upload a TXT",
  "form.axe.sampleNote": "Uses sample_axe.txt shipped with the repository.",
  "form.source.download": "Download the sample ↓",
  "form.axe.format":
    "Format: PK0 X0 Y0, then D (straight) / C (curve, with XC/YC/R) blocks. See docs/INPUT_FORMAT.md in the repository.",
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

  "footer.verseLabel": "Surah Taha 20:114",
  "footer.verseArabic": "وَقُل رَّبِّ زِدْنِي عِلْمًا",
  "footer.verseTranslation": "“My Lord, increase me in knowledge.” — Surah Taha, 20:114",
  "footer.poweredByLabel": "Powered by Beamstack — opens beam-stack.com in a new tab",
  "footer.poweredBy": "Powered by",
  "footer.beamstack": "Beamstack",
  "footer.version": "Road Designer v{version}",
} as const;

export type MessageKey = keyof typeof en;
