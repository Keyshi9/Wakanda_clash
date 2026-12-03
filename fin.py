# Écran de fin de WAKANDA CLASH (issue #23)
# Affiche « Victoire » ou « Défaite » et un bouton pour revenir à l'écran d'accueil.

import pygame  # on importe Pygame pour dessiner
from config import LARGEUR, HAUTEUR, BLANC, NOIR, GRIS, BLEU_BOUTON, BLEU_BORD, BLEU_TOUR, ROUGE_TOUR  # réglages de config.py


class EcranFin:
    """Écran affiché quand la partie est terminée."""

    def __init__(self):
        self.police_titre = pygame.font.SysFont("arial", 48, bold=True)  # grande police pour le résultat
        self.police_texte = pygame.font.SysFont("arial", 20)  # police normale pour le message et le bouton
        self.victoire = True  # True = le joueur a gagné, False = il a perdu
        self.bouton = pygame.Rect(0, 0, 200, 50)  # rectangle du bouton : 200 px de large, 50 px de haut
        self.bouton.center = (LARGEUR // 2, HAUTEUR // 2 + 60)  # on place le bouton au milieu, un peu plus bas

    def choisir_resultat(self, victoire):
        """Retient si la partie est gagnée (True) ou perdue (False)."""
        self.victoire = victoire  # on garde le résultat pour l'afficher

    def clic_sur_accueil(self, position):
        """Renvoie True si la position de la souris est dans le bouton."""
        return self.bouton.collidepoint(position)  # collidepoint vérifie si le point est dans le rectangle

    def draw(self, ecran):
        """Dessine tout l'écran de fin."""
        ecran.fill(BLANC)  # on efface l'écran en le remplissant de blanc

        if self.victoire:  # si le joueur a gagné
            texte_titre = "Victoire !"  # le titre affiché
            couleur = BLEU_TOUR  # en bleu, la couleur du joueur
            message = "Les 3 tours rouges sont détruites."  # explication du résultat
        else:  # sinon le joueur a perdu
            texte_titre = "Défaite"  # le titre affiché
            couleur = ROUGE_TOUR  # en rouge, la couleur de l'adversaire
            message = "Les 3 tours bleues sont détruites."  # explication du résultat

        titre = self.police_titre.render(texte_titre, True, couleur)  # on crée l'image du titre
        ecran.blit(titre, titre.get_rect(center=(LARGEUR // 2, HAUTEUR // 2 - 70)))  # on colle le titre au-dessus du centre

        explication = self.police_texte.render(message, True, GRIS)  # on crée l'image du message
        ecran.blit(explication, explication.get_rect(center=(LARGEUR // 2, HAUTEUR // 2 - 20)))  # on le colle sous le titre

        pygame.draw.rect(ecran, BLEU_BOUTON, self.bouton, border_radius=8)  # on dessine l'intérieur du bouton
        pygame.draw.rect(ecran, BLEU_BORD, self.bouton, width=2, border_radius=8)  # on dessine le bord du bouton

        texte = self.police_texte.render("Retour à l'accueil", True, NOIR)  # on crée le texte du bouton
        ecran.blit(texte, texte.get_rect(center=self.bouton.center))  # on colle le texte au centre du bouton
