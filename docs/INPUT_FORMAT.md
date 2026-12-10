# Formats d'entrée — Road Designer V 1.0

Ce document décrit les **deux fichiers d'entrée** attendus par l'application :

| Fichier | Description | Exemple bundle |
|---|---|---|
| `axe.txt` ou `.xml` | Tracé en plan (segments droits, courbes circulaires, clothoïdes), grammaire axe ou LandXML 1.2 (§ 1.6) | `samples/sample_axe.txt`, `samples/sample_axe_clothoide.txt`, `samples/sample_axe_clothoide.xml` |
| `terrain.csv` | Modèle Numérique de Terrain (semis de points X, Y, Z) | `samples/sample_terrain.csv` |

---

## 1. Le fichier `axe.txt`

### 1.1 Grammaire

Le fichier décrit le tracé sous forme d'une **suite de segments** :

- une **première ligne** donne le point de départ (PK, X, Y) ;
- chaque segment suivant est introduit par un mot-clé :
  - `D{n}` — segment **droit** (ligne droite) ;
  - `C{n}` — segment en **courbe** circulaire ;
  - `K{n}` — **clothoïde** de raccordement ;
- chaque segment est immédiatement suivi de **la station d'arrivée** (PK, X, Y).

```
First line          : PK0    X0    Y0
Straight (segment droit):
  D{n}    GIS = ...   length
  PK   X   Y                              ← station de fin
Curve (courbe circulaire):
  C{n}    XC = xc
          YC = yc
          R  = radius    length           ← rayon signé
  PK   X   Y                              ← station de fin
Clothoïde:
  K{n}    A = a       length              ← paramètre A (m)
  PK   X   Y                              ← station de fin
```

### 1.1 bis Clothoïdes

- La courbure d'une clothoïde varie linéairement le long du PK, de celle de l'élément qui la précède à celle de
  l'élément qui la suit (0 sur un `D`, `1/R` signé sur un `C`) ; elle part de la station précédente, tangente à
  l'élément précédent. Sa longueur est l'écart des PK de ses deux stations.
- Une clothoïde en premier ou en dernier, ou accolée à une autre clothoïde, est une erreur qui cite sa ligne.
- Un avertissement est émis si le point final calculé s'écarte de plus de 0,1 m de la station donnée, ou si `A`
  s'écarte de plus de 1 % de `√(L / |Δκ|)` (Δκ : écart de courbure entre ses deux extrémités).

```
 K1     A =   200.000     80.000          ← clothoïde, A = 200 m, L = 80 m
               230.000    448215.352    255080.651
```

### 1.2 Convention de signe sur R

| Signe de R | Sens de la courbe |
|---|---|
| **+** | virage à gauche (sens trigonométrique) |
| **−** | virage à droite |

### 1.3 Unités

- Distances et coordonnées : **mètres**
- Rayons : **mètres**
- GIS : **grades** — info indicative, non utilisée par le moteur

### 1.4 Exemple annoté

```
               1512.101    447289.137    254023.033   ← P1 : station de départ
                                                        PK = 1512.101 m
                                                        X  = 447 289.137 m (Lambert)
                                                        Y  = 254 023.033 m

 D1     GIS = 254.706g     38.350                     ← Segment droit n° 1, L = 38.35 m
               1550.451    447260.090    253997.992   ← P2 : station de fin du D1

 C1     XC = 447276.414                               ← Courbe circulaire n° 1
        YC = 253979.057                                  Centre (XC, YC)
        R  =     25.000    19.856                        Rayon = 25 m (gauche), L = 19.856 m
               1570.308    447251.467    253980.683   ← P3 : station de fin du C1

 D2     GIS = 204.143g     19.428
               1589.735    447250.203    253961.296

 C2     XC = 447200.309
        YC = 253964.548
        R  =    -50.000    18.203                     ← R négatif → virage à droite
               1607.938    447245.775    253943.743
 …
```

### 1.5 Règles & pièges

1. La **continuité** des stations doit être respectée : la station d'arrivée d'un segment est la station de départ du suivant.
2. La **longueur** donnée sur la ligne `D` ou `R = … L` doit être **cohérente** avec la distance euclidienne entre stations (un avertissement est affiché sinon).
3. Le PK doit être **strictement croissant**.
4. Les chiffres décimaux utilisent le **point** comme séparateur (`25.000`, jamais `25,000`).

### 1.6 Tracé LandXML 1.2

Un fichier dont le premier caractère non blanc est `<` est lu comme LandXML 1.2 ; tout autre suit la grammaire
ci-dessus. `samples/sample_axe_clothoide.xml` est le tracé de `samples/sample_axe_clothoide.txt`.

| Élément | Lecture |
|---|---|
| `<Alignment>` | le premier sous `<Alignments>` ; s'il y en a plusieurs, un avertissement cite leur nombre et celui lu |
| `staStart` | PK de départ (0 s'il est absent) ; les PK s'enchaînent par le `length` de chaque élément |
| `<Line>` | segment droit `D` ; sans `length`, la distance `<Start>`–`<End>` |
| `<Curve>` | courbe `C` : `<Center>`, `radius` (à défaut `<Start>`–`<Center>`), `length` ; `rot="ccw"` donne R positif, `rot="cw"` R négatif |
| `<Spiral>` | clothoïde `K` (`spiType="clothoid"` ou absent) : courbure de `1/radiusStart` à `1/radiusEnd` (`INF` = 0), signée par `rot`, sur `length` ; cap de départ vers `<PI>`, à défaut la tangente de l'élément précédent |

- Un point s'écrit **`nord est`** (`northing easting`) ; il est permuté en `(X, Y)` et ses coordonnées gardées telles quelles.
- Un avertissement cite son PK quand un `<Start>` est à plus de 0,1 m du `<End>` précédent, ou quand la courbure d'extrémité
  d'une `<Spiral>` diffère de plus de 1 % de celle de l'élément voisin.
- **Ignorés** : `<Profile>`, `<Surfaces>` et tout autre élément ; la ligne rouge reste optimisée et le terrain reste le CSV.
- **Refusés** (erreur citant l'élément) : aucun `<Alignment>`, un `<CoordGeom>` vide, tout autre enfant de `<CoordGeom>`
  (`<IrregularLine>`, `<Chain>`…), une `<Spiral>` d'un autre `spiType` ; un élément sans `<Start>` ou `<End>`, une
  `<Curve>` sans `<Center>`, une `<Curve>` ou `<Spiral>` sans `length` ou sans `rot="ccw"`/`"cw"`, une première
  `<Spiral>` sans `<PI>`.

```
<Alignment name="Axe clothoide" staStart="0.000">
  <CoordGeom>
    <Line length="150.000">
      <Start>255000.000 448000.000</Start>          ← nord est : Y = 255 000, X = 448 000
      <End>255051.303 448140.954</End>
    </Line>
    <Spiral rot="ccw" length="80.000" radiusStart="INF" radiusEnd="500.000" spiType="clothoid">
      …
```

---

## 2. Le fichier `terrain.csv`

### 2.1 Structure

Trois colonnes obligatoires, séparées par des virgules :

```
X,Y,Z
447289.137,254023.033,778.853
447286.454,254020.720,778.598
…
```

- **X**, **Y** : coordonnées planimétriques dans le **même CRS** que l'axe (Lambert-Maroc, UTM, ou local — l'application ne reprojette pas).
- **Z** : cote en mètres.

### 2.2 Densité recommandée

| Type de projet | Espacement type | Notes |
|---|---|---|
| Avant-projet sommaire    | 5–10 m  | Restitué à partir d'un DEM SRTM ou photogrammétrie aérienne. |
| Avant-projet détaillé    | 1–5 m   | Levé topographique GPS RTK ou LiDAR. |
| Projet d'exécution       | < 1 m   | Levé terrestre dense. |

Le moteur construit un TIN (Delaunay) à partir des points. **Toute la zone parcourue par l'axe et sa bande transverse (≥ ± `cross_section_extent`) doit être couverte** ; en dehors de l'enveloppe convexe le moteur passe à la "plus proche voisine" et émet un avertissement.

### 2.3 Génération automatique pour tests

Si vous n'avez pas encore de MNT pour la zone, **`samples/synth_terrain.py`** crée un terrain synthétique plausible à partir de votre axe :

```bash
python -m samples.synth_terrain \\
    --axe samples/sample_axe.txt \\
    --out samples/sample_terrain.csv \\
    --z-base 780 \\
    --slope 0.02 \\
    --amplitude 4 \\
    --wavelength 600 \\
    --noise 0.4
```

Le résultat est uniquement un **terrain d'essai** — ne **jamais** s'en servir pour un livrable réel.

---

## 3. Validation rapide

Avant de lancer un calcul long, vérifiez :

```bash
python main.py --axe samples/sample_axe.txt --terrain samples/sample_terrain.csv --out output
```

S'il y a des avertissements REFT (rayon < minimum, pente trop forte, tangente droite trop courte entre deux courbes…), ils sont affichés sur la console et listés dans l'onglet **« Avertissements REFT »** du fichier Excel produit.
