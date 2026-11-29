// SPDX-License-Identifier: LicenseRef-BCL-1.1
// SPDX-FileCopyrightText: 2026 Beamstack <https://beam-stack.com>
// UI strings, French (docs/INVARIANTS.md §16.1). "Powered by Beamstack" is not translated (§11).
import type { MessageKey } from "./en";

export const fr: Record<MessageKey, string> = {
  "lang.toggle": "Langue de l'interface",
  "lang.en": "EN",
  "lang.fr": "FR",

  "header.title": "Road Designer",
  "header.version": "V 1.0",
  "header.tagline":
    "Génération de livrables BET (DXF + XLSX + PDF) à partir d'un fichier axe et d'un MNT. Standards REFT (Maroc). Toutes les annotations sont en français.",

  "app.submitFailed": "Échec de l'envoi du formulaire.",

  "contact.aboutKicker": "À propos de BeamStack",
  "contact.aboutTitle": "Un logiciel métier à construire ?",
  "contact.aboutBody":
    "BeamStack construit des outils d'ingénierie de haut niveau accessibles à toutes les équipes. Road Designer transforme un axe en plan et un MNT en livrables BET prêts à relire — un exemple d'un workflow répétitif devenu outil métier.",
  "contact.newsletter": "S'abonner à la newsletter BeamStack ↗",
  "contact.ideaKicker": "Une idée de logiciel ?",
  "contact.ideaTitle": "Qu'est-ce que vous voulez construire ?",
  "contact.nameLabel": "Nom / organisme",
  "contact.emailLabel": "Contact",
  "contact.messageLabel": "Le workflow à transformer",
  "contact.messagePlaceholder":
    "Exemple : je saisis des données terrain, je refais les mêmes calculs, puis je prépare un rapport et des plans…",
  "contact.send": "Envoyer",
  "contact.mailSubject": "Idée logicielle — {name}",
  "contact.mailNoName": "sans nom",
  "contact.mailName": "Nom / organisme : {value}",
  "contact.mailContact": "Contact : {value}",

  "footer.verseLabel": "Sourate Taha 20:114",
  "footer.verseArabic": "وَقُل رَّبِّ زِدْنِي عِلْمًا",
  "footer.verseTranslation": "« Seigneur, accrois-moi en science. » — Sourate Taha, 20:114",
  "footer.poweredByLabel": "Powered by Beamstack — ouvre beam-stack.com dans un nouvel onglet",
  "footer.poweredBy": "Powered by",
  "footer.beamstack": "Beamstack",
  "footer.version": "Road Designer v{version}",
};
