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

- `src/board/arcades.ts` décrit le quartier, les bâtiments, les cases, les rues et la position des figurines. Les données du plan sont indépendantes de Three.js.
- `src/scene/board.ts` assemble la scène et gère la caméra, la sélection et la libération des ressources.
- `src/scene/ground.ts` dessine les sols. Les modules de `src/scene/models` dessinent les bâtiments, le décor et les figurines. Ces modules sont les points de remplacement pour les futurs modèles 3D.
- `src/ui` contient la page Vue, son gabarit, la vue 3D, la légende et les commandes.

## Partie locale

Pour lancer la partie, démarre les deux processus depuis la racine du projet, dans deux terminaux.

```powershell
npm.cmd --prefix apps/server ci
npm.cmd --prefix apps/server run dev
```

```powershell
npm.cmd --prefix apps/web ci
npm.cmd --prefix apps/web run dev
```

Le navigateur transmet la destination et la révision courante à l’API via Vite. Le serveur conserve les parties en mémoire et les identifie avec un cookie de session. Lua applique les trois actions par joueur et valide les déplacements selon les connexions du plateau, dont les entrées des bâtiments. Après le deuxième joueur, les zombies jouent côté serveur, une action toutes les 1,5 seconde. Le Rôdeur a 1 PV et 2 actions, le Rapide 2 PV et 1 action, et le Titan 3 PV et 1 action.

Le mode actuel alterne deux joueurs sur le même écran. Les comptes et le multijoueur réseau restent à implémenter.




## Cartes et combat

Le serveur gère les deux mains, le sac de six cartes et le catalogue. Ranger ou équiper une carte est gratuit pendant son tour. Une arme à deux mains exige les deux mains libres. Le module d’élan équipé donne son bonus au début du prochain tour.

Fouiller une case intérieure inexplorée coûte une action et ajoute une carte au sac. Une attaque coûte une action. La portée est mesurée le long de la ligne de vue, en respectant les murs et les portes fermées. Deux armes du même type utilisables contre la cible combinent leurs dés. Au contact, les zombies attaquent avec des D6 et le joueur lance ses dés de défense, dont le dé supplémentaire du bouclier équipé. Chaque réussite en défense annule une touche.

Chaque survivant commence avec une arme commune équipée et un sac vide. Les fouilles donnent des cartes communes (60 %), inhabituelles (25 %), rares (12 %) ou épiques (3 %). Les objets inutilisables occupent une place dans le sac et peuvent être jetés.


Un zombie blessé retrouve tous ses PV à la prochaine action de jeu. Les dégâts de plusieurs dés d’une même attaque s’additionnent. Une morsure réussie et non bloquée inflige 1 dégât pour le Rôdeur, 2 pour le Rapide ou 3 pour le Titan.

## Portails et caméra

Le serveur tire une carte de zombies en réserve au début de chaque tour de survivant. La carte désigne un portail en bordure et ajoute un ou deux zombies à son total du même type. Entrer sur la case de ce portail fait apparaître toute sa réserve. En fin de phase ennemie, un autre tirage fait apparaître ses renforts immédiatement. Le panneau Portails zombies montre les réserves agrégées et les dernières apparitions. Chaque carte de zombies utilise les mêmes probabilités, avec 65 % de Rôdeurs, 30 % de Rapides et 5 % de Titans.

La caméra suit la figurine active. Le bouton Vue d’ensemble permet de regarder la carte entière puis de revenir au suivi. Le glisser et la molette donnent la main jusqu’au prochain changement de figurine active.


Les deux survivants démarrent en A7, au bord de la carte. Chaque bâtiment occupe une rangée de trois cases. À la première ouverture réussie de sa porte, le serveur tire une carte de zombies pour chacune des deux pièces latérales. La case d’entrée reste libre.


## Objectifs de la mission

Pour évacuer les Arcades, récupère la batterie de secours en fouillant la case G4 de l’atelier municipal, élimine au moins cinq zombies et sécurise le plateau. Une fois ces objectifs remplis, rassemble tous les survivants encore debout sur la sortie K9. La batterie est un objet d’équipe et ne prend aucune place dans un sac.

## Progression

Les survivants commencent au niveau 1. Une élimination donne un niveau. Récupérer un objet de mission ou atteindre le quota d’éliminations donne trois niveaux au survivant qui le réalise. Le niveau est plafonné à 20.

Les niveaux 1 à 4 donnent des tirages de portail à ×0,5, arrondis à l’entier inférieur. Les paliers suivants sont 5 (×1), 10 (×2) et 15 (×3). Le niveau le plus élevé de l’équipe fixe la taille des nouveaux tirages de portail. Les cartes d’apparition dans les bâtiments et les réserves accumulées conservent leur taille. Le joueur 1 reçoit le pistolet simple et le joueur 2 un fusil simple à deux mains qui inflige deux dégâts par touche.



Enjamber une barricade en feu coûte deux actions à un survivant et demande une confirmation. Les budgets de base sont de trois actions aux niveaux 1 à 4, quatre aux niveaux 5 à 9, cinq aux niveaux 10 à 14 et six aux niveaux 15 à 20. Un palier atteint pendant le tour accorde immédiatement l’action supplémentaire.

Une attaque cible une case. Les touches sont affectées aux Rôdeurs, puis aux Rapides, puis aux Titans. Plusieurs touches d’une même attaque peuvent achever un zombie. Une touche ne traverse pas sa cible. Les bonus équipés peuvent ajouter des dégâts par touche (maximum trois) ou abaisser le seuil de réussite.


## Ligne de vue et bruits

Les tirs suivent une ligne droite. Une diagonale est possible depuis ou vers une grande case de quatre carrés si les passages de part et d’autre du coin sont ouverts. Les zombies poursuivent d’abord le survivant visible le plus proche. Sans ligne de vue, ils recherchent le bruit accessible le plus fort, puis le plus proche en cas d’égalité.

Un déplacement ou une fouille fait un bruit de niveau 1, une tentative d’ouverture de porte un bruit de niveau 2 et un tir un bruit de niveau 3. Chaque case garde son bruit maximal jusqu’à la fin de la phase ennemie.

Chaque survivant dispose de 1 à 5 fouilles par case intérieure. Le serveur tire ce quota lors de la première fouille réussie du survivant sur la case. Les quotas sont indépendants. Un objet de mission reste unique pour toute l’équipe et sa récupération consomme une fouille du survivant qui le trouve.

Les haies séparent les jardins de la rue et bloquent la ligne de vue. Un survivant dépense deux actions pour en franchir une. Si aucun survivant ne voit la case d’arrivée, un jet de 1 sur un D6 y fait surgir un Rôdeur. Entrer sur la chaussée inondée J7 coûte deux actions.

Un zombie doit partager la case de sa cible pour mordre. Un survivant peut entrer dans une case occupée. Pour ressortir, le coût normal du passage est multiplié par deux fois le nombre de zombies vivants sur sa case.

Les zombies contournent les haies intactes. Ils peuvent emprunter les trouées du quartier pour entrer dans les jardins.
