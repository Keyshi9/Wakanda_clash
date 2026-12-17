# Écran d'accueil de WAKANDA CLASH (issue #18)
# Affiche le titre et un bouton « Jouer ». Un clic sur le bouton affiche les règles, puis lance la partie.

import pygame  # on importe la bibliothèque Pygame pour faire la fenêtre et les dessins
from interface import Interface  # l'affichage de la partie
from hud import HUD  # le HUD (jauge d'élixir et boutons) de hud.py
from fin import EcranFin  # l'écran de fin (Victoire / Défaite) de fin.py
from aide import EcranAide  # l'écran « Comment jouer » de aide.py
from partie import Partie, DeploiementRefuse  # l'état du jeu (sans Pygame) et l'erreur quand une pose est refusée
from config import LARGEUR, HAUTEUR, FPS, BLANC, NOIR, GRIS, BLEU_BOUTON, BLEU_BORD, JOUEUR  # tous les réglages viennent de config.py


class EcranAccueil:
    """Écran avec le titre du jeu et le bouton « Jouer »."""

    def __init__(self):
        self.police_titre = pygame.font.SysFont("arial", 40, bold=True)  # grande police pour le titre
        self.police_texte = pygame.font.SysFont("arial", 20)  # petite police pour le sous-titre et le bouton
        self.bouton = pygame.Rect(0, 0, 160, 50)  # rectangle du bouton : 160 px de large, 50 px de haut
        self.bouton.center = (LARGEUR // 2, HAUTEUR // 2 + 40)  # on place le bouton au milieu, un peu plus bas

    def clic_sur_jouer(self, position):
        """Renvoie True si la position de la souris est dans le bouton."""
        return self.bouton.collidepoint(position)  # collidepoint vérifie si le point est dans le rectangle

    def draw(self, ecran):
        """Dessine tout l'écran d'accueil."""
        ecran.fill(BLANC)  # on efface l'écran en le remplissant de blanc

        titre = self.police_titre.render("WAKANDA CLASH", True, NOIR)  # on crée l'image du texte du titre
        ecran.blit(titre, titre.get_rect(center=(LARGEUR // 2, HAUTEUR // 2 - 80)))  # on colle le titre en haut du centre

        sous_titre = self.police_texte.render("Un joueur contre des vagues", True, GRIS)  # on crée le sous-titre
        ecran.blit(sous_titre, sous_titre.get_rect(center=(LARGEUR // 2, HAUTEUR // 2 - 35)))  # on le colle sous le titre

        pygame.draw.rect(ecran, BLEU_BOUTON, self.bouton, border_radius=8)  # on dessine l'intérieur du bouton
        pygame.draw.rect(ecran, BLEU_BORD, self.bouton, width=2, border_radius=8)  # on dessine le bord du bouton

        texte = self.police_texte.render("Jouer", True, NOIR)  # on crée le texte « Jouer »
        ecran.blit(texte, texte.get_rect(center=self.bouton.center))  # on colle le texte au centre du bouton


def main():
    pygame.init()  # on démarre Pygame
    ecran = pygame.display.set_mode((LARGEUR, HAUTEUR))  # on ouvre la fenêtre verticale
    pygame.display.set_caption("WAKANDA CLASH")  # on écrit le nom du jeu dans la barre de la fenêtre
    horloge = pygame.time.Clock()  # l'horloge sert à limiter le jeu à 60 images par seconde

    accueil = EcranAccueil()  # on crée l'écran d'accueil
    interface = Interface()  # on crée l'affichage de la partie
    hud = HUD()  # on crée le HUD affiché sous l'arène
    fin = EcranFin()  # on crée l'écran de fin
    aide = EcranAide()  # on crée l'écran « Comment jouer »
    partie = None  # la partie est créée au clic sur « Commencer »
    ecran_actuel = "accueil"  # on commence sur l'écran d'accueil

    dt = 0.0  # durée de la dernière image, en secondes
    en_cours = True  # tant que c'est True, le jeu continue
    while en_cours:  # boucle principale : elle tourne 60 fois par seconde
        for evenement in pygame.event.get():  # on regarde tout ce que le joueur a fait (clics, touches...)
            if evenement.type == pygame.QUIT:  # si le joueur ferme la fenêtre
                en_cours = False  # on arrête la boucle
            if evenement.type == pygame.MOUSEBUTTONDOWN and ecran_actuel == "accueil":  # clic pendant l'accueil
                if accueil.clic_sur_jouer(evenement.pos):  # si le clic est sur le bouton « Jouer »
                    ecran_actuel = "aide"  # on montre d'abord comment jouer
            elif evenement.type == pygame.MOUSEBUTTONDOWN and ecran_actuel == "aide":  # clic sur l'écran d'aide
                if aide.clic_sur_commencer(evenement.pos):  # si le clic est sur le bouton « Commencer »
                    partie = Partie()  # on crée une partie neuve
                    hud.selection = None  # une nouvelle partie démarre sans troupe choisie
                    ecran_actuel = "partie"  # on passe à l'écran de la partie
            elif evenement.type == pygame.MOUSEBUTTONDOWN and ecran_actuel == "partie":  # clic pendant la partie
                clic_sur_bouton = hud.clic(evenement.pos)  # le HUD regarde si on a cliqué sur un bouton de troupe
                if not clic_sur_bouton:  # si le clic n'était pas sur un bouton, on essaie de poser la troupe choisie
                    x = evenement.pos[0]  # position horizontale du clic
                    y = evenement.pos[1]  # position verticale du clic
                    try:  # on essaie de poser la troupe, la Partie vérifie si c'est permis
                        partie.poser_troupe(JOUEUR, hud.selection, x, y)  # pose la troupe et retire son coût d'élixir
                    except DeploiementRefuse as refus:  # si la pose est refusée (pas d'élixir, mauvais camp...)
                        hud.montrer_message(refus.message)  # le HUD affiche le message court donné par la Partie (#22)
            elif evenement.type == pygame.MOUSEBUTTONDOWN and ecran_actuel == "fin":  # clic sur l'écran de fin
                if fin.clic_sur_accueil(evenement.pos):  # si le clic est sur « Retour à l'accueil »
                    ecran_actuel = "accueil"  # on revient à l'écran d'accueil

        if ecran_actuel == "partie":  # si une partie est en cours
            partie.mettre_a_jour(dt)  # on fait avancer le temps (élixir...)
            if partie.terminee:  # si toutes les tours d'un camp sont détruites
                fin.choisir_resultat(partie.gagnant == JOUEUR)  # victoire si le gagnant est le joueur
                ecran_actuel = "fin"  # on passe à l'écran de fin

        if ecran_actuel == "accueil":  # si on est sur l'accueil
            accueil.draw(ecran)  # on dessine l'accueil
        elif ecran_actuel == "aide":  # si on est sur l'écran « Comment jouer »
            aide.draw(ecran)  # on dessine les règles
        elif ecran_actuel == "fin":  # si la partie est terminée
            fin.draw(ecran)  # on dessine l'écran de fin
        else:  # sinon on est dans la partie
            interface.draw(ecran, partie)  # on dessine la partie
            elixir = int(partie.joueurs[JOUEUR].elixir)  # le HUD affiche des unités entières
            hud.draw(ecran, elixir)  # on dessine le HUD par-dessus la bande du bas

        pygame.display.flip()  # on affiche à l'écran tout ce qu'on vient de dessiner
        dt = horloge.tick(FPS) / 1000  # on attend pour rester à FPS images/s ; tick renvoie des millisecondes

    pygame.quit()  # on ferme Pygame proprement


if __name__ == "__main__":  # ce bloc s'exécute seulement si on lance ce fichier directement
    main()  # on lance le jeu
