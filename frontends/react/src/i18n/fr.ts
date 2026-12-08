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

  "form.stepsLabel": "Étapes du formulaire",
  "form.step1": "Données d'entrée",
  "form.step2": "Géométrie & REFT",
  "form.step3": "Section & mise en page",
  "form.step4": "Cartouche",

  "form.inputs.title": "Axe en plan et terrain",
  "form.axe.label": "Axe en plan",
  "form.source.sample": "Exemple bundle",
  "form.axe.upload": "Charger un TXT",
  "form.axe.sampleNote": "Utilise sample_axe.txt fourni avec le dépôt.",
  "form.source.download": "Télécharger l'exemple ↓",
  "form.axe.format":
    "Format : PK0 X0 Y0, puis blocs D (droite) / C (courbe, avec XC/YC/R). Voir docs/INPUT_FORMAT.md dans le dépôt.",
  "form.terrain.label": "Terrain (MNT)",
  "form.terrain.upload": "Charger un CSV X,Y,Z",
  "form.terrain.synthetic": "Générer synthétique",
  "form.terrain.syntheticNote":
    "Un MNT plausible sera généré côté serveur autour de l'axe (paramètres par défaut).",
  "form.terrain.sampleNote": "Utilise sample_terrain.csv fourni avec le dépôt.",

  "form.geometry.title": "Catégorie REFT et géométrie horizontale",
  "form.category.label": "Catégorie de route",
  "form.category.CAT_1": "CAT 1 — 80-100 km/h",
  "form.category.CAT_2": "CAT 2 — 60-80 km/h",
  "form.category.CAT_3": "CAT 3 — 40-60 km/h",
  "form.roadWidth.label": "Largeur de chaussée [m]",
  "form.roadWidth.hint": "Utilisée pour les bords en plan, les profils en travers et les cubatures.",
  "form.sampling.label": "Pas d'échantillonnage [m]",
  "form.rPlanMin.label": "Rayon minimum en plan [m]",
  "form.rPlanMin.hint": "Chaque arc du tracé sous ce rayon ajoute un avertissement.",
  "form.clothoidMode.label": "Raccordements progressifs (clothoïdes)",
  "form.clothoidMode.file": "Tels que dans le fichier axe",
  "form.clothoidMode.compute": "Calculés selon la catégorie",
  "form.clothoidLMin.label": "Longueur minimale de clothoïde [m]",
  "form.deversMax.label": "Dévers maximal [%]",
  "form.rDeversMin.label": "Rayon sous lequel l'extérieur se relève [m]",
  "form.rNonDeverse.label": "Rayon à partir duquel le profil en toit est conservé [m]",
  "form.rNonDeverse.hint": "Entre les deux rayons, la chaussée est un seul plan incliné vers l'intérieur.",

  "form.vertical.title": "Ligne rouge — minima REFT",
  "form.rSummit.label": "R minimum sommet [m]",
  "form.rSag.label": "R minimum cuvette [m]",
  "form.maxRadius.label": "R plafond [m]",
  "form.maxPente.label": "Pente maximale [%]",
  "form.minTangent.label": "Longueur min entre PVI [m]",
  "form.minStraight.label": "Longueur min tangente droite [m]",
  "form.minStraight.hint":
    "Distance droite entre la fin d'une courbe verticale et le début de la suivante.",
  "form.maxGradeChange.label": "Seuil de création de PVI [fraction]",
  "form.band.label": "Bande verticale d'optimisation",
  "form.band.hint": "Fraction de l'amplitude TN dans laquelle SLSQP peut déplacer chaque PVI.",

  "form.section.title": "Section type / cubatures",
  "form.crownSlope.label": "Dévers normal [%]",
  "form.accotementWidth.label": "Largeur accotement [m]",
  "form.accotementSlope.label": "Pente accotement [%]",
  "form.ditchDepth.label": "Profondeur fossé [m]",
  "form.ditchWidth.label": "Largeur fossé [m]",
  "form.talusDeblai.label": "Talus déblai H/V",
  "form.talusRemblai.label": "Talus remblai H/V",
  "form.ptStep.label": "Profils en travers : tous les N profils",
  "form.ptExtent.label": "Étendue PT ± [m] (0 = auto)",
  "form.ptExtent.hint": "Défaut = 1.5 × largeur de chaussée par côté.",

  "form.layout.title": "Mise en page / PDF",
  "form.sheetLength.label": "Longueur par planche A1 [m]",
  "form.hScale.label": "Échelle H DXF",
  "form.vScale.label": "Échelle V DXF (exagération)",
  "form.dpi.label": "PDF DPI",
  "form.planH.label": "Plan PDF — Échelle H 1/N (0 = auto)",
  "form.planV.label": "Plan PDF — Échelle V 1/N (0 = auto)",
  "form.ptH.label": "PT PDF — Échelle H 1/N (0 = auto)",
  "form.ptV.label": "PT PDF — Échelle V 1/N (0 = auto)",
  "form.ptV.hint": "Défaut H 1:100 / V 1:25 sur A4 portrait, avec ajustement auto si trop haut.",

  "form.cartouche.title": "Cartouche",
  "form.company.label": "Nom de l'entreprise",
  "form.company.hint": "Apparaît en gros en haut de chaque page PDF.",
  "form.company.error": "Requis pour générer les PDFs.",
  "form.projet.label": "Projet",
  "form.maitreOuvrage.label": "Maître d'ouvrage",
  "form.bet.label": "BET",
  "form.designer.label": "Concepteur",
  "form.planN.label": "N° de plan",
  "form.indice.label": "Indice",
  "form.date.label": "Date",
  "form.echelleH.label": "Échelle H",
  "form.echelleV.label": "Échelle V",

  "form.prev": "← Précédent",
  "form.next": "Suivant →",
  "form.generate": "Générer",
  "form.generating": "Génération en cours…",
  "form.loadingSamples": "Chargement des exemples…",
  "form.missing.company": "nom de l'entreprise (étape 4)",
  "form.missing.axe": "fichier axe en plan (étape 1)",
  "form.missing.terrain": "CSV terrain (étape 1)",
  "form.missing": "Renseignez : {items}.",
  "form.sampleError.title": "Échec du chargement de l'exemple",
  "form.sampleError.fallback": "Impossible de charger le fichier d'exemple.",

  "job.empty":
    "Renseignez le formulaire puis cliquez sur « {generate} » pour lancer un calcul — le statut du job et les téléchargements apparaîtront ici.",
  "job.queued": "En file d'attente…",
  "job.running": "Calcul en cours (ligne rouge, cubatures, DXF, PDF)…",
  "job.done": "Terminé",
  "job.error": "Erreur",
  "job.stage": "{stage}{counter}…",
  "job.pageCounter": " — page {page} / {pages}",
  "job.download.dxf": "DXF",
  "job.download.xlsx": "XLSX",
  "job.download.pdfPlan": "PDF Plan",
  "job.download.pdfPt": "PDF Profils en travers",
  "job.warnings": "{count} avertissement(s) REFT",

  "preview.unavailable": "Aperçu indisponible : {error}",
  "preview.loading": "Chargement de l'aperçu…",
  "preview.title": "Aperçu interactif",
  "preview.tab.profile": "Profil en long",
  "preview.tab.bruckner": "Bruckner",
  "preview.tab.plan": "Tracé en plan",
  "preview.noteLead": "Aperçu simplifié",
  "preview.noteBody":
    " — utile pour une vérification rapide, mais non coté et non à l'échelle. Pour les documents définitifs, référez-vous aux fichiers",
  "preview.fileDxf": "DXF",
  "preview.filePdf": "PDF",
  "preview.noteAnd": "et",
  "preview.noteEnd": "téléchargés.",
  "preview.series.tn": "TN",
  "preview.series.projet": "Projet",
  "preview.series.bruckner": "M(PK)",
  "preview.series.axis": "Axe",
  "preview.series.edgeLeft": "Bord gauche",
  "preview.series.edgeRight": "Bord droit",
  "preview.axis.pk": "PK (m)",
  "preview.axis.elevation": "Cote (m)",
  "preview.axis.bruckner": "M(PK) [m³]",
  "preview.axis.x": "X",
  "preview.axis.y": "Y",

  "chart.hint": "Molette = zoom · glisser = déplacer",
  "chart.reset": "Réinitialiser la vue",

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

  // Bandeau de consentement (§16.2). TO-CONFIRM : texte en attente de l'accord du propriétaire (§16.5).
  "consent.label": "Choix de stockage",
  "consent.text":
    "Avec votre accord, ce site conserve la langue de l'interface et un décompte anonyme de vos visites et générations, dans ce navigateur uniquement. Rien n'est envoyé à un serveur et aucun cookie n'est déposé.",
  "consent.privacy": "Politique de confidentialité",
  "consent.accept": "Accepter",
  "consent.refuse": "Refuser",

  // Demande d'abonnement (§16.4). TO-CONFIRM : texte en attente de l'accord du propriétaire (§16.5).
  "ask.title": "Restez informé",
  "ask.text":
    "Vous avez utilisé Road Designer à plusieurs reprises. Abonnez-vous à la newsletter BeamStack pour connaître les nouvelles versions et les nouveaux outils. Votre téléchargement démarre dans tous les cas.",
  "ask.subscribe": "S'abonner et télécharger",
  "ask.decline": "Non merci, télécharger",
  "ask.close": "Fermer et télécharger",

  // Politique de confidentialité (§16.5). TO-CONFIRM : texte en attente de l'accord du propriétaire (§16.5).
  "privacy.title": "Politique de confidentialité",
  "privacy.intro":
    "Road Designer ne dépose aucun cookie et ne charge aucun script tiers. Avec votre accord, il conserve ces entrées dans le stockage local de ce navigateur :",
  "privacy.consentKey":
    "votre choix de stockage : choice (accepté ou refusé), version (la version de cette politique à laquelle vous avez répondu) et at (la date de votre réponse). Il est conservé même si vous refusez, pour ne pas vous reposer la question à chaque visite.",
  "privacy.langKey": "la langue d'interface choisie (en ou fr), conservée seulement si vous avez accepté.",
  "privacy.usageKey":
    "un décompte anonyme, conservé seulement si vous avez accepté : visits (visites), generations (générations terminées), last_seen (votre dernier chargement de page) et asked (nombre d'affichages de l'invitation à la newsletter).",
  "privacy.local":
    "Rien dans ces entrées ne quitte votre navigateur : elles ne sont jamais envoyées à un serveur et ne contiennent aucun identifiant. Effacer les données de ce site dans votre navigateur les supprime.",
  "privacy.uploads":
    "Les fichiers que vous téléversez (axe et terrain) sont envoyés au backend de Road Designer pour produire vos livrables. Ils ne sont pas conservés : ils sont supprimés avec leur tâche au premier nettoyage après ses 30 minutes, ainsi que les fichiers générés.",
  "privacy.back": "← Retour à Road Designer",

  "footer.privacy": "Politique de confidentialité",
  "footer.verseLabel": "Sourate Taha 20:114",
  "footer.verseArabic": "وَقُل رَّبِّ زِدْنِي عِلْمًا",
  "footer.verseTranslation": "« Seigneur, accrois-moi en science. » — Sourate Taha, 20:114",
  "footer.poweredByLabel": "Powered by Beamstack — ouvre beam-stack.com dans un nouvel onglet",
  "footer.poweredBy": "Powered by",
  "footer.beamstack": "Beamstack",
  "footer.version": "Road Designer v{version}",
};
