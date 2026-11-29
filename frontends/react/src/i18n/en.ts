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
