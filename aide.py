# Écran « Comment jouer » de WAKANDA CLASH
# Il s'affiche après le clic sur « Jouer » et explique les règles avant de commencer la partie.

import pygame  # on importe Pygame pour dessiner
from config import LARGEUR, HAUTEUR, BLANC, NOIR, GRIS, BLEU_BOUTON, BLEU_BORD, BLEU_TOUR  # réglages de config.py

# Les lignes d'explication, dans l'ordre où le joueur va jouer
REGLES = [
    "1. Choisis une troupe en bas de l'écran :",
    "    Soldat, Tank ou Rapide.",
    "2. Clique dans ton camp (la partie bleue,",
    "    en haut) pour poser la troupe.",
    "3. Chaque troupe coûte de l'élixir.",
    "    L'élixir remonte tout seul avec le temps.",
    "4. Tes troupes avancent toutes seules et",
    "    attaquent l'ennemi le plus proche.",
    "5. Des vagues rouges arrivent par le bas :",
    "    défends tes 3 tours bleues !",
]


class EcranAide:
    """Écran qui explique comment jouer, avec un bouton « Commencer »."""

    def __init__(self):
        self.police_titre = pygame.font.SysFont("arial", 34, bold=True)  # grande police pour le titre
        self.police_texte = pygame.font.SysFont("arial", 18)  # police pour les règles
        self.police_but = pygame.font.SysFont("arial", 18, bold=True)  # police en gras pour le but du jeu
        self.bouton = pygame.Rect(0, 0, 180, 50)  # rectangle du bouton : 180 px de large, 50 px de haut
        self.bouton.center = (LARGEUR // 2, HAUTEUR - 110)  # on place le bouton en bas de l'écran

    def clic_sur_commencer(self, position):
        """Renvoie True si la position de la souris est dans le bouton."""
        return self.bouton.collidepoint(position)  # collidepoint vérifie si le point est dans le rectangle

    def draw(self, ecran):
        """Dessine tout l'écran d'aide."""
        ecran.fill(BLANC)  # on efface l'écran en le remplissant de blanc

        titre = self.police_titre.render("Comment jouer", True, NOIR)  # on crée l'image du titre
        ecran.blit(titre, titre.get_rect(center=(LARGEUR // 2, 90)))  # on colle le titre en haut

        y = 160  # hauteur de la première ligne de règle
        for ligne in REGLES:  # on écrit les règles une par une
            texte = self.police_texte.render(ligne, True, GRIS)  # on crée l'image de la ligne
            ecran.blit(texte, (50, y))  # on colle la ligne à 50 px du bord gauche
            y = y + 30  # on descend pour la ligne suivante

        but = self.police_but.render("But : détruire les 3 tours rouges.", True, BLEU_TOUR)  # le but du jeu en bleu
        ecran.blit(but, but.get_rect(center=(LARGEUR // 2, y + 30)))  # on le colle sous les règles

        pygame.draw.rect(ecran, BLEU_BOUTON, self.bouton, border_radius=8)  # on dessine l'intérieur du bouton
        pygame.draw.rect(ecran, BLEU_BORD, self.bouton, width=2, border_radius=8)  # on dessine le bord du bouton

        texte = self.police_texte.render("Commencer", True, NOIR)  # on crée le texte du bouton
        ecran.blit(texte, texte.get_rect(center=self.bouton.center))  # on colle le texte au centre du bouton
