# Jeu de plateau coopératif

## Structure

| Dossier | Responsabilité |
| --- | --- |
| `apps/web/src/ui` | Écrans Vue et interface de partie. |
| `apps/web/src/scene` | Plateau Three.js, sélection des cases et animation des figurines. |
| `apps/web/src/game-client` | Connexion au serveur, envoi des actions et état reçu par le navigateur. |
| `apps/web/public/models` | Modèles 3D servis au navigateur. |
| `apps/server/src/core/domain` | Règles Lua du plateau, des tours, des survivants et des robots. |
| `apps/server/src/core/application/usecases` | Cas d’usage Lua qui orchestrent la création et le déroulement des parties. |
| `apps/server/src/core/application/ports` | Entrées des cas d’usage et interfaces pour leurs dépendances techniques. |
| `apps/server/src/adapters/primary/transport` | Réception des messages réseau et traduction en commandes de jeu. |
| `packages/protocol` | Contrat des messages échangés entre le client TypeScript et le serveur Lua. |

## Déroulement prévu

1. La scène 3D détecte un clic et transmet l’identifiant de la case au client de jeu.
2. Le client envoie une demande de déplacement au serveur.
3. Le transport appelle un cas d’usage. Le domaine Lua valide le déplacement et calcule le nouvel état.
4. Le client reçoit le résultat confirmé. Vue actualise les points d’action et Three.js anime la figurine.

Le domaine Lua est indépendant du réseau, du stockage et du rendu. Les cas d’usage dépendent du domaine. Les adaptateurs appellent les cas d’usage et convertissent les messages réseau à la frontière du serveur. Le contrat réseau décrit les échanges et le domaine conserve ses propres modèles.

## Prototype web

Depuis `apps/web`, lance `npm ci` puis `npm run dev`. La commande `npm run build` vérifie TypeScript et construit l’application.

- `src/board/arcades.ts` et `src/board/sables.ts` décrivent chacun une carte : bâtiments, rues, portails, obstacles. `src/board/plan.ts` en tire les cases et les portes, `src/board/maps.ts` en tient la liste. Le serveur et le navigateur lisent les mêmes plans, indépendants de Three.js.
- `src/scene/scenery/theme.ts` rassemble les teintes, la lumière et les enseignes de chaque carte ; `scenery/relief.ts` modèle les dunes. `models/arcadesScenery.ts` et `models/desertScenery.ts` posent le décor.
- `src/scene/board.ts` assemble la scène et gère la caméra, la sélection et la libération des ressources.
- `src/scene/ground.ts` dessine les sols. Les modules de `src/scene/models` dessinent les bâtiments, le décor et les figurines. Ces modules sont les points de remplacement pour les futurs modèles 3D.
- `src/scene/dice.ts` lance les dés en 3D : une seule table, réutilisée par les combats, les portes et les haies. Un clic pose les dés tout de suite.
- `src/scene/scenery/surfaces.ts` lit deux planches de textures : celle de la carte et une planche commune aux objets et aux personnages. Les images d’origine sont dans `art/textures` ; `planche.py` les assemble. `scenery/materials.ts` dit quelle matière porte chaque pièce.
- `src/scene/rendering.ts` baisse la qualité d’image tout seul quand la machine peine, et remonte dès que l’image redevient fluide.
- `src/ui` contient la page Vue, son gabarit, la vue 3D, la légende et les commandes.

## Partie locale

Depuis Git Bash, à la racine du projet, `lancer.sh` démarre le serveur puis le client et ouvre le jeu dans le navigateur. Ctrl+C arrête les deux. Au premier lancement, il installe les dépendances.

```bash
./lancer.sh
```

Sans Git Bash, démarre les deux processus à la main, dans deux terminaux.

```powershell
npm.cmd --prefix apps/server ci
npm.cmd --prefix apps/server run dev
```

```powershell
npm.cmd --prefix apps/web ci
npm.cmd --prefix apps/web run dev
```

Le navigateur transmet la destination et la révision courante à l’API via Vite. Le serveur conserve les parties en mémoire et les identifie avec un cookie de session. Lua applique les trois actions par joueur et valide les déplacements selon les connexions du plateau, dont les entrées des bâtiments. Après le dernier survivant encore debout, les robots jouent côté serveur : ils avancent tous en même temps, un pas toutes les 0,9 seconde, puis frappent un par un, toutes les 1,8 seconde. La caméra suit celui qui est le plus près d’un survivant.

Le mode actuel alterne trois joueurs sur le même écran. Le tour passe au joueur suivant dès que toutes les actions sont dépensées ; le bouton Fin du tour sert à finir plus tôt. Une fois la partie gagnée ou perdue, le bouton Nouvelle partie en relance une. Les comptes et le multijoueur réseau restent à implémenter.




## Cartes et combat

Le serveur gère les deux mains de chaque survivant, le sac de six cartes et le catalogue. Ranger ou équiper une carte est gratuit pendant son tour. Une arme à deux mains exige les deux mains libres. Le module d’élan équipé donne son bonus au début du prochain tour.

Fouiller une case intérieure inexplorée coûte une action et ajoute une carte au sac. Une attaque coûte une action. La portée est mesurée le long de la ligne de vue, en respectant les murs et les portes fermées. Chaque attaque utilise une seule arme ou aptitude, choisie dans la fenêtre d’attaque. Au contact, les robots attaquent avec des D6 et le joueur lance ses dés de défense, dont le dé supplémentaire du bouclier équipé. Chaque réussite en défense annule une touche.

Chaque survivant commence avec une arme commune équipée et un sac vide. Les fouilles donnent des cartes communes (60 %), inhabituelles (25 %), rares (12 %) ou épiques (3 %). Les objets inutilisables occupent une place dans le sac et peuvent être jetés.


Un robot garde ses blessures d’une attaque à l’autre.

## Robots

| Robot | PV | Actions | Touche à | Dégâts | Particularités |
| --- | --- | --- | --- | --- | --- |
| Rôdeur | 1 | 2 | 5+ | 1 | S’il voit un survivant au début du tour des robots, il transmet sa position à dix cases. Le détruire coupe le signal. Touche à 4+ s’il partage sa case avec un autre Rôdeur. |
| Rapide | 2 | 3 | 4+ | 2 | Saute haies, dunes, remparts, barricades et eau. Vise le survivant isolé, puis le plus blessé. Frappe une fois et se replie. |
| Titan | 5 | 1 | 3+ | 2 | Blindé de face : 1 dégât de moins par touche, sauf au contact, dans le dos ou s’il est marqué. Frappe toute la case. Enfonce portes fermées et barricades. À 2 PV ou moins, il explose à la fin du tour des robots : 2 dégâts sur sa case, 1 autour, 3 aux robots. |

Un robot suit d’abord un survivant visible, puis le signal d’un Rôdeur, puis un bruit, puis fait sa ronde. Entrer dans l’eau ou le sable mou termine le tour d’un Rôdeur ou d’un Titan.

Le réseau compte les attaques de l’équipe. Trois tirs, ou trois attaques de mêlée, en une manche, s’ils sont plus nombreux que l’autre type, annoncent une parade : à la manche suivante, ce type d’attaque doit faire 1 de plus au dé.

## Actions de classe

Elles sont décrites dans `apps/server/src/core/domain/specials.lua`.

| Survivant | Actions |
| --- | --- |
| Tireuse | Marquer (gratuit) : cible prioritaire de l’équipe, +1 dégât, blindage ignoré. Viser jambes, arme ou capteur : 1 de plus à faire au dé, le robot perd cette fonction jusqu’à la fin de la manche. Sans avoir bougé, elle tire avec 1 de bonus. |
| Médecin | Relever un allié tombé sur sa case (2 actions, 1 PV). Adrénaline (1 action) : 1 action de plus au prochain tour d’un allié. Gagne 1 niveau pour 2 PV rendus et 2 niveaux par allié relevé. |
| Combattant de mêlée | Gagne de la rage en touchant, en détruisant au contact et en perdant des PV (5 au maximum). Repousser (1 action, et 2 points de rage contre un Titan), Fureur (3 points de rage : 2 dés de plus), Provoquer (gratuit). Enfonce les portes sans jet, avec un bruit fort. |

Tout survivant peut fermer une porte ouverte pour 1 action. Seul un Titan peut l’enfoncer ; elle ne se referme plus ensuite.

## Portails et caméra

Le serveur tire une carte de robots en réserve au début de chaque tour de survivant. La carte désigne un portail en bordure et ajoute un ou deux robots à son total du même type. Une réserve contient quatre robots au maximum. Entrer sur la case de ce portail fait apparaître toute sa réserve. En fin de phase ennemie, un ou plusieurs autres tirages, selon la mission, font apparaître leurs renforts immédiatement. Le panneau Portails des robots montre les réserves agrégées et les dernières apparitions. Chaque carte de robots utilise les mêmes probabilités, avec 65 % de Rôdeurs, 30 % de Rapides et 5 % de Titans.

La caméra suit la figurine active. Le bouton Vue d’ensemble permet de regarder la carte entière puis de revenir au suivi. Le glisser et la molette donnent la main jusqu’au prochain changement de figurine active.


## Cartes

L’équipe choisit sa carte, puis une de ses missions.

| Carte | Départ | Ce qui la distingue |
| --- | --- | --- |
| Quartier des Arcades (Zone 04) | A7 | Rues étroites, haies qui cachent la vue (2 actions pour les traverser), chaussée inondée. |
| Kasbah des Sables (Zone 07) | A14 | Ville fortifiée au nord-ouest, dunes au sud et à l’est. |

Règles propres au désert :

- **Dune** : sa crête cache la vue. La franchir coûte 2 actions, avec un dé d’embuscade si personne ne voit de l’autre côté.
- **Rempart** : il cache la vue. On l’escalade pour 3 actions, ou on passe par la Grande Porte, la Porte du Levant ou la brèche.
- **Sable mou** : y entrer termine le tour d’un Rôdeur ou d’un Titan. Les survivants et le Rapide y marchent normalement.
- **Sables mouvants** : 2 actions, comme la chaussée inondée.
- **Tempête** : une manche sur quatre, annoncée une manche à l’avance. Dehors, personne ne voit à plus de deux cases, robots compris.

Seul le Rapide saute les dunes et les remparts ; les autres robots les contournent.

Les trois survivants démarrent au bord de la carte. Chaque bâtiment occupe une rangée de trois cases. À la première ouverture réussie de sa porte, le serveur tire une carte de robots pour chacune des deux pièces latérales. La case d’entrée reste libre.


## Missions

L’équipe choisit une mission avant de lancer la partie. Les missions sont décrites dans `apps/server/src/core/domain/mission.lua`.

| Mission | Difficulté | Déroulement |
| --- | --- | --- |
| Évacuation des Arcades | Initiation | Trouver la batterie en G4, détruire cinq robots, rejoindre la sortie X18. |
| Les Disparus | Confirmé | Secourir trois habitants tirés au sort parmi six, puis rejoindre la sortie. |
| La Balise | Confirmé | Trouver l’émetteur en C10, brancher la balise en L15 (deux actions), puis y finir cinq manches. |
| Couper le signal | Expert | Saboter les trois portails, puis rejoindre la sortie. |
| L’Eau du Puits | Initiation | Kasbah. Trouver la vanne en M10, réparer la pompe en L8 (deux actions), détruire quatre robots, rejoindre la sortie V18. |
| Le Convoi perdu | Confirmé | Kasbah. Récupérer trois caisses tirées au sort parmi six, puis rejoindre la sortie. |
| Le Siège du Souk | Confirmé | Kasbah. Trouver le fusible en C10, démarrer le générateur en G4 (deux actions), puis y finir cinq manches. |
| L’Œil du Désert | Expert | Kasbah. Démonter trois antennes dans les dunes (deux actions chacune), détruire douze robots, rejoindre la sortie. |

Une étape de mission coûte une action, exige une case sans robot et fait un bruit de niveau 2. Elle donne trois niveaux au survivant qui la termine. Un portail saboté n’envoie plus de renforts. Chaque mission fixe le nombre de tirages de renforts en fin de manche (`waves`). Tant qu’une place est à tenir, d’autres tirages s’y ajoutent dans les rues voisines (six pour la balise, cinq pour le souk), avec un bruit de niveau 3 sur la place.

Quand les objectifs sont remplis, tous les survivants encore debout doivent se trouver sur la sortie, et aucun robot ne doit l’occuper. Des robots peuvent rester ailleurs sur le plateau. L’écran de fin donne une étoile pour la réussite, une si personne n’est tombé et une si l’équipe termine dans le nombre de manches prévu.

## Progression

Les survivants commencent au niveau 1. Une élimination donne un niveau. Le Médecin progresse aussi en soignant. Terminer une étape de mission ou atteindre le quota d’éliminations donne trois niveaux au survivant qui le réalise. Le niveau est plafonné à 20.

Les niveaux 1 à 4 donnent des tirages de portail à ×0,5, arrondis à l’entier supérieur. Les paliers suivants sont 5 (×1), 10 (×2) et 15 (×3). Le niveau le plus élevé de l’équipe fixe la taille des nouveaux tirages de portail. Les cartes d’apparition dans les bâtiments et les réserves accumulées conservent leur taille. Le joueur 1 (Tireuse) reçoit un fusil simple à deux mains qui inflige deux dégâts par touche, le joueur 2 (Médecin) un pistolet simple et le joueur 3 (Combattant de mêlée) un bâton.



Enjamber une barricade en feu coûte deux actions à un survivant et demande une confirmation. Les budgets de base sont de trois actions aux niveaux 1 à 4, quatre aux niveaux 5 à 9, cinq aux niveaux 10 à 14 et six aux niveaux 15 à 20. Un palier atteint pendant le tour accorde immédiatement l’action supplémentaire.

Une attaque cible une case. Les touches vont au robot marqué, puis à ceux qui ont le moins de PV. Plusieurs touches d’une même attaque peuvent achever un robot. Une touche ne traverse pas sa cible. Les bonus équipés peuvent ajouter des dégâts par touche (maximum trois) ou abaisser le seuil de réussite.


## Ligne de vue et bruits

Les tirs suivent une ligne droite. Une diagonale est possible depuis ou vers une grande case de quatre carrés si les passages de part et d’autre du coin sont ouverts. Les robots poursuivent d’abord un survivant visible, choisi selon leur type. Sans ligne de vue ni signal, ils recherchent le bruit accessible le plus fort, puis le plus proche en cas d’égalité. Un bruit s’entend à 5, 10 ou 18 cases de trajet selon son niveau.

Un déplacement ou une fouille fait un bruit de niveau 1, une tentative d’ouverture de porte un bruit de niveau 2 et un tir un bruit de niveau 3. Chaque case garde son bruit maximal jusqu’à la fin de la phase ennemie.

Chaque survivant dispose de 1 à 5 fouilles par case intérieure. Le serveur tire ce quota lors de la première fouille réussie du survivant sur la case. Les quotas sont indépendants. Un objet de mission reste unique pour toute l’équipe et sa récupération consomme une fouille du survivant qui le trouve.

Les haies séparent les jardins de la rue et bloquent la ligne de vue. Un survivant dépense deux actions pour en franchir une. Si aucun survivant ne voit la case d’arrivée, un jet de 1 sur un D6 y fait surgir un Rôdeur. Entrer sur la chaussée inondée J7 coûte deux actions.

Un robot doit partager la case de sa cible pour frapper. Un survivant peut entrer dans une case occupée. Pour ressortir, le coût normal du passage est multiplié par deux fois le nombre de robots vivants sur sa case.

Le Rôdeur et le Titan contournent les haies intactes. Ils peuvent emprunter les trouées du quartier pour entrer dans les jardins.
