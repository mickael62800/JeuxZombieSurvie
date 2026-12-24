# Terrain de Zone 04 : version « révolte des machines »

Projet préparé le 24 décembre 2026, avant toute modification du terrain. **[V]** = vérifié dans le code ou le plan, **[S]** = supposé.

**En bref**
- Le changement aide le projet : portails, bornes et câbles s'expliquent d'eux-mêmes dans une ville.
- **Il impose de revoir la palette.** Les robots sont clairs (crème, moutarde, orange) alors que les survivants sont sombres. Le sol doit donc rester dans les tons moyens, et ces trois couleurs disparaître du décor.

---

## 1. Vision adaptée

**Un quartier ordinaire, quitté en quelques heures.** Les machines y rendaient service : elles livraient, nettoyaient, réparaient. Puis elles se sont retournées. Rien de futuriste : une petite ville française, avec un équipement technique ajouté par-dessus et maintenant éteint.

Ce que le décor raconte :
- **Le service** : bornes de recharge, armoires techniques, caméras, écrans publics noirs, rails de livraison devant les commerces.
- **La révolte** : câbles arrachés, trappes forcées de l'intérieur, drones tombés, traces de chenilles, barricades montées par les habitants.
- **L'abandon** : valises ouvertes, vélo couché, table encore mise, herbe dans les joints.

Ni sang ni corps. La fin d'après-midi chaude reste ma recommandation : elle s'oppose bien au froid des machines.

### Trois règles de plus
1. **Une lumière allumée est une information de jeu.** Seuls les portails, la sortie, le feu et les indicateurs brillent. Bornes, écrans et caméras du décor sont éteints.
2. **Jamais de robot entier en décor.** Seulement des morceaux : bras, plaque, drone brisé. Toujours couchés, gris terne, sous 0,35 unité. Sinon le joueur les prendra pour des ennemis.
3. **Pas de crème, de moutarde ni d'orange en grande surface dans le décor.**

---

## 2. Palette corrigée

Clarté sur 100 [calculée] : survivants 24 à 35, **sols 48 à 59**, robots 56 à 77.

| Élément | Avant | Maintenant | Pourquoi |
|---|---|---|---|
| Dessus des murs | `#D8C8AA` | **`#9F917B`** | Se confondait avec le Rôdeur crème |
| Trottoir, bordure | `#A79D8C` | **`#948B7C`** | Trop clair sous une coque crème |
| Carrelage | `#9AA39A` | **`#868F89`** | Idem |
| Pavés de la place | `#9C8F7B` | **`#928672`** | Idem |
| Béton d'atelier | `#8F8A80` | **`#85817A`** | Idem |
| Herbe sèche | `#8A8A58` | **`#838353`** | Idem |
| Bois des portes | `#A8602F` | **`#8A5A38`** | Trop proche du Titan orange |
| Façade logement | `#B98A6C` | **`#A58370`** | Moins orangée |
| Métal technique (nouveau) | – | `#4A5558` | Bornes, trappes, armoires |
| Câbles (nouveau) | – | `#2E3033` | Fins, au ras du sol |

Inchangés : asphalte `#76736B`, terre, parquet, haies, sarcelle, eau, façades café, commerce et atelier.

**Points de vigilance**
- Le **Titan orange délavé** a presque la même clarté que le sol (56 contre environ 50). Il lui faut des articulations très sombres et un socle marqué.
- Le **Rapide moutarde** est proche du jaune du joueur 3 `#F0D66B` et de l'anneau actif `#F1B95C` [V]. Le **Titan** est proche de l'orange du bruit `#FFA459` [V].
- Les couleurs actuelles des ennemis sont encore vert, orange et rouge (`board/enemies.ts`) [V]. Je conseille **un même socle anthracite à liseré corail pour tous les robots** : le socle dit « ennemi », la silhouette et la coque disent lequel.
- Le violet sert à la fois aux portails et au joueur 2 `#B09AF8` [V]. Garder un violet plus profond pour les portails, avec une forme mécanique bien différente d'un socle rond.

---

## 3. Les portails deviennent des accès de machines

**Contrainte [V]** : les trois portails sont des cases de rue praticables, en bordure. Y entrer déclenche la réserve. La case reste donc plate, et l'architecture se place **hors du plateau**, juste derrière le bord.

| Portail | Bord | Sur la case (plat) | Hors plateau |
|---|---|---|---|
| **Arcades, A3** | Ouest, au fond de l'image | Trappe technique à deux battants | Façade d'atelier avec rideau métallique forcé, jusqu'à 3 unités |
| **Levant, Z7** | Est, côté caméra | Plaque de recharge au sol | Rangée de bornes basses, 0,9 unité maximum |
| **Quais, C18** | Sud, côté caméra | Plateau de monte-charge | Sas de livraison enterré, garde-corps bas, 0,9 unité maximum |

Est et sud doivent rester bas : à l'angle par défaut, un volume haut y cacherait le plateau.

**États**, avec le même signal pour les trois :
- *Réserve vide* : plaque fermée, éteinte.
- *Réserve chargée* : joints entrouverts, lueur violette. C'est le fonctionnement actuel (`portal.ts:14`) [V].
- *Arrivée* : ouverture brève et vapeur. À prévoir plus tard.

Le relief actuel monte à 0,16 alors que les pions sont posés à 0,07 [V] : la nouvelle plaque doit affleurer le sol.

**Apparitions dans les bâtiments** : à l'ouverture d'une porte, les deux pièces latérales peuvent recevoir des robots [V]. Une **alcôve de recharge domestique, vide et éteinte**, dans une pièce de chaque bâtiment suffit à l'expliquer.

---

## 4. Kit : ce qui change

| Pièce | Dimensions (unités) | Quantité | Triangles/pièce | Total |
|---|---|---|---|---|
| Portails (3 modèles, plaque plate) | Ø 1,9, h ≤ 0,04 | 3 | 1 500 | 5 000 |
| Structures d'arrivée hors plateau | selon tableau ci-dessus | 3 | 2 500 | 8 000 |
| Alcôve ou borne de recharge | 0,7 × 0,4, h 1,5 | ~25 | 600 | 15 000 |
| Armoire technique de rue | 0,9 × 0,4, h 1,3 | 6 | 300 | 2 000 |
| Caméra sur lampadaire ou mur | 0,3 | 12 | 250 | 3 000 |
| Écran public éteint | 0,9 de large, h 2,4 | 5 | 400 | 2 000 |
| Câbles (droit, courbe, arraché) | h ≤ 0,03 | ~40 | 120 | 5 000 |
| Drones et morceaux de robots | ≤ 0,8, h ≤ 0,35 | ~14 | 600 | 8 000 |
| Traces de chenilles, huile, brûlures | peintes au sol | ~30 | 2 | – |

- **Retirés** : fourgon crème, sacs-poubelle, papiers.
- **Fourgon** : devient un véhicule de livraison autonome gris-vert, sans cabine.
- **Barricades** : meubles, planches et portières, tournées contre les machines. Les flammes restent.
- **Batterie en G4** : colle parfaitement au nouvel univers. Atelier municipal avec établi, bras démonté et chargeur.
- **Sortie X18** : barrage tenu par des humains, lanterne verte.

**Nouveau total : environ 430 000 triangles**, contre 400 000. Le budget d'objets dessinés (≤ 150) et de téléchargement (≤ 9 Mo) ne change pas [S].

**Robots** : viser toujours 8 000 à 12 000 triangles pour le Rôdeur et le Rapide, 15 000 pour le Titan, plus rare (5 % des tirages [V]). Des coques rigides supportent bien l'allègement.

---

## 5. Étapes : ajustements

- **Étape 1** (lumière, palette, hauteurs) : utiliser directement la palette corrigée. Toujours faisable sans planche.
- **Étape 3** (zone témoin A6-F9) : y ajouter une borne éteinte, un câble, un drone brisé et une caméra, pour valider l'univers dès le premier essai.
- **Étape 7** (portails) : à avancer juste après l'étape 4, car ils portent désormais l'histoire.
- **Test de lisibilité** : poser côte à côte un Rôdeur crème, un Titan orange, la Tireuse et la Médecin sur **chacune** des matières de sol.

---

## 6. Prompts à copier

**Ces huit prompts remplacent les précédents.** Format paysage 3:2. Joindre `art/tireuse/reference.png` comme référence de style, puis l'image 1 validée à partir de la planche 2.

**1. Ambiance du plateau** (fond sombre voulu : elle ne sert pas à modéliser)
```
Stylized semi-realistic 3D game render of a miniature tabletop diorama: a small French town district abandoned after a machine uprising, seen from a high orthographic isometric camera, about 55 degrees above the horizon, rotated 27 degrees. Grid-based streets of worn mid-grey asphalt with stone kerbs, dry grass gardens separated by rounded waist-high hedges, a small cobbled market square, several one-room-deep houses shown as open dollhouse cutaways: no roofs, walls cleanly cut at waist height with a taupe top edge, full-height dark wooden doors standing in their frames, simple furniture and an empty robot charging alcove against the back walls. Clues of the uprising: unlit charging stations, dark blank public screens, torn black cables along the kerbs, a crashed delivery drone, security cameras on street lamps, a barricade of furniture and planks with small flames. At the edge of the board, a forced-open metal service hatch in the street with a faint violet glow. Tiny figures for scale: three human survivors in dark earthy clothes, and four hostile robots, two dirty cream household androids, one slender mustard yellow pursuit android, one bulky faded orange construction robot, all clearly readable against the calm mid-tone ground. Late afternoon warm sunlight from the front left, soft teal shadows, gentle contact shadows. Rounded clean volumes, hand-painted materials, light wear, earthy palette with muted teal accents, low saturation scenery. The diorama sits on a thick base with a cut earth edge, plain dark teal background. No blood, no bodies, no text, no letters, no logos, no user interface.
```

**2. Matières de sol**
```
Texture reference sheet for a stylized semi-realistic 3D game: eight separate square ground material samples in a neat 4 by 2 grid with wide gaps, each viewed perfectly from above, flat orthographic, evenly lit, no perspective, no cast shadows. Top row: worn warm mid-grey asphalt with fine cracks; taupe stone pavement slabs; dry olive grass with small earth patches; packed brown earth with pebbles. Bottom row: worn brown wooden floorboards; grey-green ceramic floor tiles; stained workshop concrete with faint oil marks; taupe cobblestones. All samples share a similar medium brightness, neither dark nor pale. Hand-painted look, soft broad brush variation, light wear, low contrast, low saturation, each sample uniform from edge to edge so it can repeat, no large unique spots. Plain neutral light grey background. No text, no letters, no labels, no logos.
```

**3. Murs et portes**
```
Orthographic modeling reference sheet for modular building pieces of a stylized semi-realistic 3D game, all at the same scale, straight front views in the top row, matching side and top views below. Pieces: a plain plaster wall segment cleanly cut at waist height with a flat taupe top edge; the same low wall with the lower half of a window and a wooden sill; the same low wall damaged with exposed bricks; the same low wall with a small unlit electrical box and black cables; a low corner post; then three full-height doors in thick frames, twice as tall as the walls: a paneled dark brown wooden house door, a glazed shop door with muted teal wooden frame, a riveted grey metal workshop door with dents pushed from the inside. Rounded clean edges, hand-painted plaster, wood, brick and metal, light wear on the edges, earthy palette with muted teal accents. Flat even studio lighting, no cast shadows, no perspective. Plain neutral light grey background, objects well separated. No text, no letters, no labels, no logos.
```

**4. Haies, barricade et rue**
```
Orthographic modeling reference sheet of street props for a stylized semi-realistic 3D game, same scale, each object shown in front view, side view and top view. Objects: a waist-high rectangular garden hedge segment with rounded chunky leaf clusters, dark olive below and lighter dry green on top; the rounded end piece of the same hedge; an improvised street barricade built by residents from planks, an overturned table, a car door and a tire, charred, without flames; a straight taupe stone kerb segment and its corner; an old cast-iron street lamp, unlit, with a small security camera attached; a wooden street bench with metal legs. Rounded clean volumes, hand-painted materials, light wear, earthy palette with muted teal metal. Flat even studio lighting, no cast shadows, no perspective. Plain neutral light grey background, objects well separated. No text, no letters, no labels, no logos.
```

**5. Accès des robots, sortie et eau** (priorité relevée)
```
Orthographic modeling reference sheet of special board pieces for a stylized semi-realistic 3D game set after a machine uprising, same scale, each in top view, front view and three-quarter view. Objects: a flat round double-leaf service hatch flush with the asphalt, dark blue-grey metal, shown twice: closed and unlit, then slightly open with a violet glow in the seams; a flat round robot charging plate set in the ground; a flat round freight lift platform with low railings behind it; a workshop facade section with a metal roller shutter torn open from the inside; an evacuation checkpoint made of two low concrete blocks, a raised barrier arm and a small green lantern; a square section of collapsed flooded road with broken asphalt slabs around shallow teal water; a portable emergency battery with a handle. Rounded clean volumes, hand-painted metal, stone and concrete, light wear, earthy palette, violet light only on the hatch. Flat even studio lighting, no cast shadows, no perspective. Plain neutral light grey background, objects well separated. No text, no letters, no labels, no logos.
```

**6. Traces des machines**
```
Orthographic modeling reference sheet of technical street props and broken machine debris for a stylized semi-realistic 3D game set in an abandoned town after a machine uprising, same scale, front view and top view of each. Everything is switched off, with no glowing lights. Objects: a slim household robot charging alcove, empty; a street charging station with a hanging cable; a grey technical cabinet with an open door and torn wires; a public information screen on a post with a blank black display; a wall security camera; a crashed four-rotor delivery drone; a detached robot arm; a cracked empty robot shell plate; three pieces of thick black cable, straight, curved and torn. Broken robot parts are dull grey and lie flat on the ground, no complete robot anywhere. Rounded clean volumes, hand-painted metal and plastic, light rust and dust, blue-grey and earthy palette with muted teal accents. Flat even studio lighting, no cast shadows, no perspective. Plain neutral light grey background, objects well separated. No text, no letters, no labels, no logos.
```

**7. Mobilier intérieur**
```
Orthographic modeling reference sheet of compact interior furniture for a stylized semi-realistic 3D game, same scale, all pieces shallow and designed to stand against a wall, each shown in front view and top view with one small three-quarter view. The rooms were left in a hurry. Objects: a single bed with a rumpled muted teal blanket and an open suitcase; a small kitchen counter with sink and stove; a round cafe table with two chairs, one knocked over; a cafe counter with a coffee machine; a grocery shelf with a few cans and boxes without labels; a shop counter; a repair workbench with a vise, tools and a dismantled robot arm; a metal storage shelf with crates and spare parts. Rounded clean volumes, hand-painted wood, metal and fabric, light wear and dust, earthy palette with muted teal accents. Flat even studio lighting, no cast shadows, no perspective. Plain neutral light grey background, objects well separated. No text, no letters, no labels, no logos.
```

**8. Végétation, place et véhicules**
```
Orthographic modeling reference sheet of vegetation, town square props and abandoned vehicles for a stylized semi-realistic 3D game, objects at the same scale, front view and top view of each, plus side view for the vehicles. Objects: a small town tree with a light airy crown made of rounded chunky leaf clusters with visible gaps; a bare dead tree; two low bushes; three dry grass tufts; a round stone fountain with stagnant water; a wooden market stall with a faded muted teal cloth awning; a compact old European sedan in faded muted teal with a flat tire and dusty windows; a small driverless delivery van in dull grey-green with no cabin, a dark unlit sensor strip and an open rear door. Slightly chunky proportions, rounded clean volumes, hand-painted materials, light rust and wear, dry olive greens and earthy tones, low saturation. Flat even studio lighting, no cast shadows, no perspective. Plain neutral light grey background, objects well separated. No text, no letters, no license plates, no labels, no logos.
```

**À générer d'abord : 1 à 4, puis 6.** Cela suffit pour la zone témoin.

---

## 7. Décisions du propriétaire

1. **Bâtiments ouverts ou avec toits ?** → *Ouverts, murs coupés, portes entières.* Inchangé.
2. **Quel degré de technologie ?** → *Une ville ordinaire d'aujourd'hui avec quelques machines de service.* Un quartier futuriste jurerait avec la Tireuse et la Médecin.
3. **Zone témoin d'abord ?** → *Oui, A6 à F9, avec validation avant la suite.* Inchangé.

L'ambiance de fin d'après-midi se jugera directement sur l'image 1.

---

### Critical Files for Implementation
- E:\JeuxZombieSurvie\apps\web\src\scene\board.ts
- E:\JeuxZombieSurvie\apps\web\src\scene\ground.ts
- E:\JeuxZombieSurvie\apps\web\src\scene\models\portal.ts (et `building.ts`, `door.ts`, `terrain.ts`, `barricade.ts`, `arcadesScenery.ts` du même dossier)
- E:\JeuxZombieSurvie\apps\web\src\board\arcades.ts (à lire sans changer les cases ni les accès : le serveur l'importe)
- E:\JeuxZombieSurvie\apps\web\src\board\enemies.ts (couleurs des ennemis à accorder aux robots)

---

# Annexe : étude de départ

> Écrite avant le passage aux robots IA. En cas d’écart (palette, portails, kit), la première partie fait foi.

Je n'ai modifié aucun fichier et n'ai lancé ni serveur ni Blender. **[V]** = vérifié : code lu, ou plan et décor recalculés en mémoire avec vos propres modules. **[S]** = supposé ou estimé.

**En bref**
- Le terrain est laid pour trois raisons : aucune matière, un décor deux à trois fois trop bas pour les figurines, et un éclairage brut.
- Je propose un diorama en maison de poupée : murs coupés à hauteur de taille, portes entières, matières peintes, fin d'après-midi.
- On commence par une zone témoin de 6 × 4 cases autour du départ (A6 à F9).
- Le plan et les règles ne bougent pas.

---

## 1. Diagnostic

### Ce qui rend le terrain laid

| Cause | Où [V] |
|---|---|
| **Aucune matière** : une seule recette (couleur unie, rugosité 0,83), sans texture ni relief | `scene/meshFactory.ts:8` |
| **Une case = une boîte unie**, séparée par un vide de 0,03 case qui laisse voir le socle sombre. D'où le quadrillage noir et l'effet carrelage | `scene/ground.ts:13` et `:20`, socle `board.ts:58-59` |
| **Hauteurs hors d'échelle** (détail au point 5) : murs aux genoux, porte de 56 cm, arbre plus petit que la Tireuse | `building.ts:14-18`, `door.ts:9`, `arcadesScenery.ts:6-8` et `:33-43` |
| **23 couleurs de murs sans palette commune** (mauve, bleu, brique, vert…), sous un arasement crème très clair qui attire l'œil avant les personnages | `board/arcades.ts:12-34`, `building.ts:8` |
| **Chaussée aussi sombre que les personnages** : clarté 34 à 37, contre 35 pour la veste de la Tireuse, 24 pour son pantalon et 32 pour le manteau de la Médecin | `ground.ts:17` |
| **Éclairage brut** : ciel uniforme + soleil, ni rendu des tons ni occlusion. La Tireuse est éclaircie de force (× 1,7) pour compenser | `board.ts:44-54`, `marksman.ts:8` |
| **Ombres peu fines** : une carte de 2048 couvre tout le plateau, soit environ 25 points par unité | `board.ts:50-52` |
| **Murs mitoyens dessinés deux fois au même endroit** (5 pans), avec risque de scintillement | `building.ts:14-17` ; ex. Café du Square / Résidence des Forges |
| **Pièces inclinées déformées** par l'étirement 2,6 / 1 / 2,6 (planches, dalles, feuillages aplatis) | `board.ts:29`, `barricade.ts:12-13`, `terrain.ts:23-27` |
| **Décor posé là où se tiennent les pions** : voitures à 0,34 case du centre en B7 et 0,27 en J3, arbres à 0,22 en J6 et W6, bancs de la place à 0,25 et 0,35 | `arcadesScenery.ts:12-43` |
| **Le plateau flotte dans le vide**, rues coupées net | `board.ts:21`, dégradé `ui/style.css:3` |

**Le décor est aussi coûteux pour ce qu'il montre [V]** : 2 494 objets séparés pour 83 000 triangles, dont 900 objets pour les seules haies. Avec les ombres, cela fait jusqu'à environ 5 000 ordres de dessin en vue d'ensemble [S]. Un beau décor bien regroupé peut donc coûter moins cher que l'actuel.

### Ce qui est bon et à garder [V]
- `board/arcades.ts` : plan pur, sans Three.js, **que le serveur importe aussi** (`main.mjs:2`, `transport/board.mjs:1`). Les règles en dépendent.
- Une fonction de dessin par famille : ce sont les points de remplacement prévus par le README.
- Le clic ne vise que les boîtes de case et les panneaux de porte (`board.ts:70`, `:230`). Les murs ne le bloquent jamais.
- Les bâtiments sans toit, la caméra (angle, suivi, vue d'ensemble) et la logique de tous les anneaux.
- Le repli de `marksman.ts` : l'ancien pion reste si le modèle manque.

---

## 2. Vision

**Un diorama de quartier abandonné, posé sur un socle, en fin d'après-midi.** Soleil chaud venant de l'avant gauche à environ 50°, ombres sarcelle douces, végétation sèche qui regagne du terrain. L'ambiance est mélancolique et habitée, pas horrifique.

Trois règles donnent la lisibilité :

1. **Sols clairs et calmes, personnages sombres et riches.** Clarté des sols entre 48 et 66, personnages entre 24 et 35.
2. **Les couleurs vives sont réservées au jeu.** Cyan, violet, jaune, vert zombie, rouge d'attaque et orange feu n'apparaissent jamais dans le décor. Le portail est la seule exception.
3. **Le centre de chaque case reste vide** : rayon de 0,38 case (place de quatre pions), aucun relief. Le décor vit sur les bords et dans les angles.

| Élément | Couleur | | Élément | Couleur |
|---|---|---|---|---|
| Asphalte | `#76736B` à `#87837A` | | Haie, bas / haut | `#4F6340` / `#6F8050` |
| Trottoir, bordure | `#A79D8C` | | Arasement des murs | `#D8C8AA` |
| Herbe sèche | `#8A8A58` | | Sarcelle (volets, métal peint) | `#3F6F70` |
| Terre | `#8B7355` | | Bois des portes | `#A8602F` |
| Parquet | `#9A7850` | | Eau | `#3F6A72` |
| Carrelage | `#9AA39A` | | Pavés de la place | `#9C8F7B` |
| Béton d'atelier | `#8F8A80` | | Fond autour du socle | `#1B2A2E` |

**Façades : quatre teintes au lieu de 23**, une par usage. Le joueur reconnaît le bâtiment à sa couleur.
- Logement : ocre rosé `#B98A6C`
- Café : sarcelle passé `#6F918C`
- Commerce : brique `#A8664C`
- Atelier : gris-vert `#838C80`

Une légère variation par bâtiment évite l'uniformité.

**Limites de case** : remplacer le vide noir par un joint peint discret (dalle, fissure, liseré d'herbe), environ 12 % plus sombre que le sol. La grille complète peut se renforcer en mode attaque.

**Densité** : un accent visuel pour 3 ou 4 cases, avec des zones de repos.

**Taille à l'écran** : la figurine fait environ 41 px de haut au zoom de suivi par défaut, et environ 68 px sur votre capture, prise presque au zoom maximal [S, calculé pour une scène de 650 px de haut]. La beauté viendra donc des silhouettes, des valeurs et des ombres de contact, pas des microdétails. Je conseille de passer le zoom de suivi (`board.ts:103`) de 1,48 à environ 2,1.

---

## 3. Kit de pièces

### Le plan réel [V]
26 × 18 cases, soit 369 zones :
- 152 rues + 1 sortie, 4 cases inondées
- 110 petits jardins et 31 grands (2 × 2), 2 grandes places
- 69 pièces intérieures dans 23 bâtiments : 10 logements, 6 ateliers, 4 commerces, 3 cafés
- 23 portes, 180 segments de haie (tous d'une case), 4 barricades, 3 portails

Rues : 137 droites, 9 croix, 8 T, 2 coudes, 1 bout.
Murs sans doublons : 179 pans, dont 23 avec porte, et 46 cloisons.

### Les pièces
Largeur en cases, hauteur en unités (1 case = 2,6 unités).

| Famille | Dimensions | Variantes | Quantité | Triangles/pièce | Total |
|---|---|---|---|---|---|
| Sols (maillage unique généré) | plan | 8 matières + taches, fissures, marquages | 369 zones | – | 10 000 |
| Bordures | 1 × 0,11, h 0,12 | droite, angle, abaissée | ~280 | 60 | 17 000 |
| Murs coupés | 1 × 0,10, h 1,1 | plein, fenêtre, abîmé, tuyaux | 156 | 450 | 70 000 |
| Poteaux d'angle | 0,12 × 0,12 | 1 | ~90 | 120 | 11 000 |
| Cloisons | 0,43 × 0,07, h 1,0 | 2 | 46 | 200 | 9 000 |
| Portes (cadre + battant) | baie 0,70, h 2,2 | logement, vitrine, atelier | 23 | 1 400 | 32 000 |
| Haies | 1 × 0,20, h 1,0 | 3 + embout | 180 | 600 | 108 000 |
| Mobilier de pièce | fond ≤ 0,28, contre le mur | chambre, cuisine, café, commerce, atelier × 2 | 46 | 900 | 41 000 |
| Arbres | tronc hors zone libre, h 4 à 5 | 2 vivants, 1 mort | ~17 | 1 800 | 31 000 |
| Touffes, buissons | 0,1 à 0,25 | 4 | ~250 | 40 | 10 000 |
| Épaves | 1,6 × 0,7, h 1,7 | berline, camionnette | 5 | 3 500 | 17 000 |
| Barricades | 0,85 × 0,2, h 1,1 | 1 + flammes animées | 4 | 2 500 | 10 000 |
| Portails | Ø 0,72, h ≤ 0,3 | vide / chargé | 3 | 1 500 | 5 000 |
| Chaussée inondée | 1 × 1 | effondrée, promenade | 4 | 800 | 3 000 |
| Rue et place | – | lampadaire, banc, fontaine, étal, jardinière | ~20 | 300 à 2 000 | 8 000 |
| Petits débris | ≤ 0,15 | caisse, pneu, sac, planches, papiers | ~60 | 150 | 9 000 |
| Sortie + socle du diorama | – | 1 | 1 | – | 5 000 |

**Total : environ 400 000 triangles pour tout le plateau**, l'équivalent de six Tireuses, avec une cinquantaine de modèles uniques.

**Voitures** : une voiture à l'échelle occupe près de deux cases, or toutes les rues sont praticables. Il faut les placer dans les grands jardins, sur une frange décorative hors plateau, ou à demi noyées près des cases inondées. Jamais au centre d'une rue.

---

## 4. Technique

### Branchement sans toucher aux règles
- **`board/arcades.ts` inchangé** pour les cases, portes, haies et barricades.
- **Nouveau `board/scenery.ts`**, pur lui aussi : il lit le plan et renvoie une liste « pièce, position, rotation, variante, teinte ». Il supprime les murs en double. La variante dépend de l'identifiant de la case : même décor à chaque partie.
- **Nouveau `scene/kit.ts`** : charge un seul `quartier.glb`, retrouve les pièces par nom et les regroupe.
- **Boîtes de case et panneaux de porte conservés mais invisibles**, comme surfaces de clic. Le lanceur de rayon de Three.js ne teste que les calques, pas la visibilité [V].
- **Décor dans un groupe non étiré** (position = case × 2,6), pour supprimer les déformations. Pions et indicateurs restent dans `board`.
- **Contrainte ferme** : sol jouable à y = 0,065, car les anneaux sont entre 0,071 et 0,105 [V].

### Repli
Par famille : si une pièce manque, l'ancienne fonction (`drawHedge`, `drawBuilding`…) dessine sa version. Cela permet aussi d'avancer famille par famille sans casser le jeu.

### Matières
- **Deux atlas de 2048** (couleur + normales) : architecture, puis objets et végétation. À 96 points par unité, cela couvre le zoom maximal en écran double densité.
- **Sols** : textures répétables de 1024, une répétition toutes les 4 cases.
- La recette de `kit.py` se réutilise : projection de planche, usure des arêtes, occlusion, cuisson en atlas. **À extraire dans un module commun**, car les vues et repères actuels sont propres aux personnages (`kit.py:10`).

### Ombres et lumière
- **Occlusion des pièces** : cuite dans l'atlas, comme pour la Tireuse.
- **Contact au sol** le long des murs et haies : une carte unique peinte au chargement à partir du plan. Zéro téléchargement, toujours juste.
- **Ombre du soleil** : temps réel, mais cadrée sur la zone visible, donc nettement plus fine au zoom de suivi.
- **Réglages de départ** : soleil `#FFD9A0`, ciel `#BFD3D6`, rebond `#6B5540`, rendu des tons « Neutral » qui respecte les couleurs peintes. Supprimer ensuite l'éclaircissement × 1,7 de la Tireuse.
- **Indicateurs** : matière insensible à la lumière, avec un fin contour sombre, pour garder la même couleur partout.
- **Post-traitement** : aucun au départ. Vignettage en CSS, halos en images. L'occlusion d'écran n'est à tester qu'à la fin.

### Budgets

| | Aujourd'hui | Cible |
|---|---|---|
| Objets dessinés (hors ombres) | 2 494 [V] | ≤ 150 |
| Triangles du décor | 83 000 [V] | ≤ 400 000 |
| Téléchargement du décor | 0 | ≤ 9 Mo [S] |
| Images/s | ~67 avec un personnage | ≥ 60, plancher 45 en pleine horde |

**Le vrai danger est la foule, pas le décor.** Vingt zombies à 65 000 triangles feraient 1,3 million, doublés par les ombres, pour des silhouettes de 41 px. Visez **8 000 à 12 000 triangles par zombie** et une version de jeu des survivants autour de 15 000 à 20 000.

---

## 5. Échelle : le problème principal

La Tireuse mesure 1,99 unité (1,73 × 1,15) : 1 m = 1,15 unité, et une case = 2,26 m. L'étirement agrandit le plateau en largeur, **mais pas en hauteur** (`board.ts:29`) [V].

| Élément | Hauteur actuelle | Équivalent réel | Cible |
|---|---|---|---|
| Mur | 0,47 à 0,61 | 41 à 53 cm | 1,1 (coupé, ~95 cm) |
| Porte | 0,64 | 56 cm | 2,2 (~1,90 m) |
| Haie | ~0,55 | 48 cm | 1,0 |
| Barricade, hors flammes | ~0,5 | 43 cm | 1,1 |
| Arbre | ~1,2 | 1,05 m | 4 à 5 |
| Lampadaire | ~0,8 | 68 cm | 3,2 |
| Voiture | 0,65 de **long** | 57 cm | ~4,2 de long |

**Recommandation : ne toucher ni à l'étirement 2,6 ni aux figurines, et refaire toutes les hauteurs.** La largeur des cases est bonne : quatre pions y tiennent.

**Pourquoi 1,1 pour les murs** : la caméra regarde à 55,7° [V]. Au-delà d'environ 1,1, le mur de devant commence à cacher le socle coloré d'un pion centré dans la pièce. Une porte de 2,2 ne masque que ses pieds. Des murs entiers (~2,9) cacheraient les trois quarts de la pièce.

**Arbres** : couronne ajourée, ou estompée quand un pion est derrière.

---

## 6. Étapes

| # | Livrable visible en jeu | Dépend de |
|---|---|---|
| **0** | **Préparation** : enregistrer le travail en cours dans git (beaucoup de fichiers non validés [V]), captures « avant », mesure images/s | – |
| **1** | **Lumière, palette et hauteurs**, avec les formes actuelles : rendu des tons, soleil, indicateurs insensibles à la lumière, asphalte éclairci, 4 teintes de façades | 0, sans planche |
| **2** | **Sols** sur tout le plateau : matières peintes, joints discrets, bordures, ombres de contact, socle | 1 + planche 2 |
| **3** | **Zone témoin A6 à F9** : maison A8-C8 et sa porte, rue de départ, carrefour D7, barricade B7/C7, haies, jardins. **Validation du propriétaire** | 2 + planches 1, 3, 4 |
| **4** | **Murs, portes, haies et barricades** sur tout le quartier | 3 validée |
| **5** | **Intérieurs** : les 4 types de bâtiment | 4 + planche 5 |
| **6** | **Végétation, place, épaves** | 4 + planches 6, 7 |
| **7** | **Portails, sortie, eau, flammes animées** | 4 + planche 8 |
| **8** | **Finition** : estompage des arbres, qualité adaptative, repli testé | tout |

L'étape 1 est la meilleure affaire : gros gain visuel, sans modélisation ni planche. Les étapes 5, 6 et 7 sont indépendantes entre elles.

**Test de lisibilité à chaque étape** : une capture en vue d'ensemble et une en suivi, avec 3 survivants, des zombies et tous les anneaux affichés. En moins de 2 secondes, on doit trouver le survivant actif, les portes et les zones d'attaque.

**Risques**
- **Planches IA incohérentes** entre elles ou fausses en perspective : elles donnent le style, les cotes viennent du tableau. Joindre l'image d'ambiance validée aux générations suivantes.
- **Décor trop chargé** : règle du centre vide, contrôlée par un petit script sur le plan.
- **Répétition visible** des 180 haies et 156 murs : 3 ou 4 variantes, miroir, légère teinte.
- **Caméra libre** : tournée ou couchée, les murs et arbres masquent davantage. Limiter l'inclinaison basse (`board.ts:39`) si besoin.
- **Images/s** : je ne connais pas la machine de la mesure à 67. Tester aussi sur un PC modeste.

---

## 7. Prompts d’image

Remplacés par ceux de la première partie de ce document.

## 8. Décisions du propriétaire

1. **Bâtiments ouverts ou avec toits ?** → *Ouverts, murs coupés à hauteur de taille, portes entières.* On se bat et on fouille à l'intérieur : des toits obligeraient à les faire disparaître sans cesse.
2. **Quelle ambiance ?** → *Fin d'après-midi chaude, ombres sarcelle.* La nuit serait plus angoissante, mais noierait les figurines et les accès. Elle pourra devenir une variante d'éclairage.
3. **Zone témoin d'abord, ou tout le quartier d'un coup ?** → *Zone témoin A6 à F9, et rien d'autre avant votre accord.* C'est la première chose que voit le joueur, et corriger 24 cases coûte bien moins que 468.

**À lui demander maintenant** : générer les images 1 à 4. L'étape 1 peut démarrer sans attendre.

---

### Critical Files for Implementation
- E:\JeuxZombieSurvie\apps\web\src\scene\board.ts
- E:\JeuxZombieSurvie\apps\web\src\scene\ground.ts
- E:\JeuxZombieSurvie\apps\web\src\scene\models\building.ts (avec `door.ts`, `terrain.ts`, `barricade.ts`, `arcadesScenery.ts` du même dossier)
- E:\JeuxZombieSurvie\apps\web\src\board\arcades.ts (à lire, sans changer les règles : le serveur l'importe)
- E:\JeuxZombieSurvie\art\tireuse\kit.py (avec `jeu.py`, base de la chaîne Blender à généraliser)
