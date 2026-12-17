"""Configuration centrale de WAKANDA CLASH (issue #7).

Tous les réglages du jeu sont ici : dimensions, couleurs, élixir, troupes,
tours, combat et vagues. Aucune autre partie du code ne doit contenir de
« nombre magique » : pour équilibrer le jeu, on modifie seulement ce fichier.

Les valeurs de combat sont des PROPOSITIONS du cahier des charges (à ajuster).
"""

# ---------------------------------------------------------------------------
# Fenêtre et arène (fenêtre verticale)
# ---------------------------------------------------------------------------
LARGEUR = 480                      # largeur de la fenêtre en pixels
HAUTEUR = 800                      # hauteur de la fenêtre en pixels
HAUTEUR_ARENE = 640                # hauteur de l'arène ; le reste (en bas) est le HUD
MILIEU = HAUTEUR_ARENE // 2        # y de la ligne pointillée centrale
FPS = 60                           # images par seconde
DUREE_MESSAGE = 2                  # durée d'affichage d'un message de refus, en secondes (#22)

# ---------------------------------------------------------------------------
# Joueurs (identifiants)
# ---------------------------------------------------------------------------
JOUEUR = 1                         # le joueur humain : camp bleu, en haut
ADVERSAIRE = 2                     # l'ordinateur : camp rouge, en bas

# ---------------------------------------------------------------------------
# Couleurs (rouge, vert, bleu)
# ---------------------------------------------------------------------------
BLANC = (255, 255, 255)
NOIR = (30, 30, 30)
GRIS = (110, 110, 110)
GRIS_LIGNE = (150, 150, 150)
TEXTE = (90, 90, 90)
FOND_HUD = (250, 250, 250)
BLEU_PALE = (224, 234, 250)        # fond du camp du joueur
ROUGE_PALE = (245, 228, 228)       # fond du camp adverse
BLEU_TOUR = (66, 133, 222)
ROUGE_TOUR = (212, 83, 83)
BLEU_BOUTON = (224, 234, 250)
BLEU_BORD = (40, 110, 210)

COULEURS_JOUEUR = {JOUEUR: BLEU_TOUR, ADVERSAIRE: ROUGE_TOUR}

# ---------------------------------------------------------------------------
# Tours (3 par camp, identiques)
# ---------------------------------------------------------------------------
NB_TOURS = 3                       # tours par camp
PV_TOUR = 700                      # points de vie d'une tour (équilibrage #30 : parties plus courtes)
TAILLE_TOUR = 44                   # côté du carré dessiné, en pixels
MARGE_TOUR = 40                    # distance entre la tour et le bord haut/bas de l'arène

# ---------------------------------------------------------------------------
# Élixir
# ---------------------------------------------------------------------------
ELIXIR_MAX = 10                    # la jauge s'arrête à 10 ; le surplus est perdu
ELIXIR_DEPART = 5                  # élixir au début de la partie
ELIXIR_PAR_SECONDE = 0.5           # 1 élixir toutes les 2 secondes

# ---------------------------------------------------------------------------
# Troupes : coût (élixir), PV, dégâts par coup, vitesse (pixels/seconde)
# ---------------------------------------------------------------------------
TROUPES = {
    "Soldat": {"cout": 3, "pv": 100, "degats": 20, "vitesse": 60},   # polyvalent
    "Tank":   {"cout": 5, "pv": 300, "degats": 30, "vitesse": 30},   # résistant et lent
    "Rapide": {"cout": 2, "pv": 60,  "degats": 10, "vitesse": 100},  # mobile et fragile
}
TYPES_TROUPES = tuple(TROUPES)     # ordre des boutons : Soldat, Tank, Rapide

RAYON_TROUPE = 8                   # rayon du point dessiné, en pixels

# Barres de points de vie au-dessus des tours et des troupes (#19)
HAUTEUR_BARRE_PV = 5               # épaisseur de la barre, en pixels
ECART_BARRE_PV = 6                 # espace entre la barre et la tour ou la troupe, en pixels
VERT_PV = (60, 180, 140)           # couleur des PV restants
FOND_BARRE_PV = (200, 200, 200)    # couleur des PV perdus
GRIS_TOUR_DETRUITE = (175, 175, 175)  # couleur d'une tour détruite (#19)
JAUNE_COUP = (255, 190, 0)         # couleur du trait dessiné quand une troupe frappe
DUREE_COUP = 0.15                  # durée d'affichage du trait après un coup, en secondes

# ---------------------------------------------------------------------------
# Combat (identique pour toutes les troupes)
# ---------------------------------------------------------------------------
PORTEE = 24                        # distance (px) à laquelle une troupe s'arrête pour frapper
COUPS_PAR_SECONDE = 2              # cadence d'attaque : deux coups par seconde (équilibrage #30)

# ---------------------------------------------------------------------------
# Vagues ennemies (l'adversaire n'a pas d'élixir)
# ---------------------------------------------------------------------------
# (secondes après le début, composition)
# Équilibrage (#30) : vagues plus tôt et plus grosses, car le jeu était trop facile
VAGUES = [
    (10,  {"Soldat": 2}),
    (24,  {"Soldat": 3, "Rapide": 2}),
    (40,  {"Soldat": 4, "Tank": 1}),
    (56,  {"Soldat": 5, "Rapide": 2}),
    (72,  {"Soldat": 5, "Rapide": 2, "Tank": 1}),
]
INTERVALLE_VAGUES = 20             # ensuite : une vague toutes les 20 secondes...
VAGUE_CROISSANCE = {"Soldat": 1}   # ...qui ajoute ces troupes à chaque nouvelle vague
Y_APPARITION_ADVERSE = HAUTEUR_ARENE - 100   # y où naissent les troupes adverses (devant leurs tours)
