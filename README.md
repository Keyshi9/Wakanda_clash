# WAKANDA CLASH

Jeu de stratégie 2D vu de dessus (Python / Pygame) — projet ProjDev1 (CPNV).
Le joueur pose des troupes (Soldat, Tank, Rapide) pour protéger ses trois tours
et détruire les trois tours adverses. Version MVP : 1 joueur contre des vagues ennemies.

Équipe : Farah, Sellé, Kodjo.

## Prérequis

- Python 3.10 ou plus récent.
- Pygame (installé avec `requirements.txt`).

## Installation

```bash
# 1. (conseillé) créer un environnement virtuel
python -m venv .venv

# 2. l'activer
#    Windows (PowerShell) : .venv\Scripts\Activate.ps1
#    Windows (cmd)        : .venv\Scripts\activate.bat
#    macOS / Linux        : source .venv/bin/activate

# 3. installer les dépendances
pip install -r requirements.txt
```

Si `pygame` ne s'installe pas (par exemple avec Python 3.14), installer la version
compatible `pygame-ce` à la place :

```bash
pip install pygame-ce
```

## Lancer le jeu

```bash
python accueil.py
```

## Comment jouer

1. Sur l'écran d'accueil, cliquer sur **Jouer** : un écran « Comment jouer » rappelle les règles,
   puis cliquer sur **Commencer**.
2. En bas de l'écran (le HUD), cliquer sur une troupe : **Soldat**, **Tank** ou **Rapide**.
3. Cliquer dans **son camp** (la moitié bleue, en haut de l'arène) pour poser la troupe.
4. Les troupes avancent toutes seules vers l'ennemi le plus proche et l'attaquent.
5. Des vagues de troupes rouges arrivent régulièrement depuis le bas de l'arène.

**Gagner** : détruire les 3 tours rouges. **Perdre** : ses 3 tours bleues sont détruites.
L'écran de fin permet de revenir à l'accueil pour rejouer.

### Élixir

- On commence avec 5 d'élixir, on gagne 1 élixir toutes les 2 secondes, maximum 10.
- Poser une troupe coûte de l'élixir. Si la pose est refusée (pas assez d'élixir,
  clic dans le camp adverse, aucune troupe choisie), un message rouge s'affiche
  sous les boutons et aucun élixir n'est retiré.

### Les troupes

| Troupe | Coût | Points de vie | Dégâts | Vitesse (px/s) |
|---|---:|---:|---:|---:|
| Soldat | 3 | 100 | 20 | 60 |
| Tank | 5 | 300 | 30 | 30 |
| Rapide | 2 | 60 | 10 | 100 |

Une troupe frappe 2 fois par seconde quand sa cible est à 24 px ou moins (un trait jaune
montre chaque coup). Chaque tour a 700 points de vie. Toutes ces valeurs se règlent dans `config.py`.

### Vagues ennemies

5 vagues à des moments fixes (10 s, 24 s, 40 s, 56 s, 72 s), de 2 à 8 troupes, puis une vague
toutes les 20 secondes avec un Soldat de plus à chaque fois. Le jeu est volontairement difficile :
il faut défendre chaque vague et regrouper ses troupes (par exemple un Tank devant et des Soldats
derrière) pour gagner.

## Architecture (résumé)

Le programme est séparé en deux parties :

- **La logique du jeu**, sans Pygame : les classes `Partie` (état de la partie, pose
  des troupes, mise à jour, fin de partie), `Joueur` (élixir), `Tour`, `Troupe`
  (déplacement, points de vie) et `Vagues` (calendrier des vagues).
- **L'interface**, avec Pygame : `EcranAccueil` (boucle principale), `HUD` (élixir,
  boutons, messages), `Interface` (arène, tours, troupes, barres de vie) et `EcranFin`.
  Elle lit l'état de la `Partie` pour le dessiner et lui envoie les clics du joueur.

Tous les réglages (tailles, couleurs, coûts, statistiques, vagues) sont dans `config.py`.

| Fichier | Contenu |
|---|---|
| `accueil.py` | écran d'accueil et boucle principale du jeu (fichier à lancer) |
| `interface.py` | dessin de l'arène, des tours, des troupes et des barres de vie |
| `hud.py` | jauge d'élixir, boutons des troupes, messages de refus |
| `fin.py` | écran de victoire ou de défaite |
| `partie.py` | classe `Partie` : règles, mise à jour, combat, fin de partie |
| `joueur.py`, `tour.py`, `troupe.py` | classes `Joueur`, `Tour` et `Troupe` |
| `vagues.py` | classe `Vagues` : calendrier des vagues ennemies |
| `config.py` | tous les réglages du jeu |
| `test_*.py` | tests automatiques |

## Lancer les tests

Les tests vérifient la logique du jeu sans ouvrir de fenêtre (120 tests).

```bash
python -m unittest
```

Pour voir le détail de chaque test :

```bash
python -m unittest -v
```

## Limites connues

- Un seul joueur contre des vagues programmées : pas de mode à deux joueurs.
- Les tours ne tirent pas, seules les troupes attaquent.
- Les troupes vont en ligne droite vers leur cible (pas de chemins ni de ponts).
- Pas de sons ni d'animations.
- Sans défense, l'ennemi gagne en moins de 40 secondes.

## Pistes après le MVP

- Mode à deux joueurs sur un seul PC.
- Jeu à deux sur deux PC du même réseau local (LAN), avec un serveur qui valide les actions.
- Tours qui attaquent les troupes à portée.

Plan de secours : si le réseau local prend trop de temps, on garde le mode à un joueur
contre les vagues, qui est complet et jouable.

## Organisation du dépôt

- `main` : version stable.
- `Develop` : branche d'intégration.
- `feature/...` : une branche par ticket, fusionnée dans `Develop` par pull request.
