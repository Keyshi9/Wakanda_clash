"""Générateur de vagues ennemies (issue #16) : logique pure, sans Pygame.

Le calendrier vient de config.py : VAGUES (les premières vagues, à des instants fixes),
puis une vague toutes les INTERVALLE_VAGUES secondes, un peu plus grosse à chaque fois
(on ajoute VAGUE_CROISSANCE à la dernière vague fixe).

Cette classe ne fait QUE calculer « quelles vagues sont dues » ; c'est Partie qui crée
les troupes (voir Partie._lancer_vagues).
"""
from config import (VAGUES, INTERVALLE_VAGUES, VAGUE_CROISSANCE, TYPES_TROUPES,
                    LARGEUR, Y_APPARITION_ADVERSE)


def placement(composition):
    """Place les troupes d'une vague : [(type, x, y), ...].

    Elles naissent sur une ligne dans le camp du bas (y = Y_APPARITION_ADVERSE), régulièrement
    espacées sur la largeur, dans l'ordre des boutons (Soldat, Tank, Rapide).
    """
    types = [type for type in TYPES_TROUPES for _ in range(composition.get(type, 0))]
    return [(type, LARGEUR * (i + 1) // (len(types) + 1), Y_APPARITION_ADVERSE)
            for i, type in enumerate(types)]


class Vagues:
    """Calendrier des vagues. `lancees` = nombre de vagues déjà demandées."""

    def __init__(self, vagues=VAGUES, intervalle=INTERVALLE_VAGUES, croissance=VAGUE_CROISSANCE):
        if not vagues:
            raise ValueError("il faut au moins une vague dans le calendrier")
        if intervalle <= 0:
            raise ValueError("l'intervalle entre les vagues doit être strictement positif")
        self.vagues = list(vagues)           # [(instant, {type: nombre}), ...]
        self.intervalle = intervalle
        self.croissance = dict(croissance)   # ajouté à chaque vague après la dernière fixe
        self.lancees = 0

    def vague(self, numero):
        """Renvoie (instant en secondes, composition) de la vague `numero` (0 = la première)."""
        if numero < 0:
            raise ValueError("le numéro de vague ne peut pas être négatif")
        if numero < len(self.vagues):
            instant, composition = self.vagues[numero]
            return instant, dict(composition)
        rang = numero - len(self.vagues) + 1           # 1 pour la première vague générée
        dernier_instant, derniere = self.vagues[-1]
        composition = dict(derniere)
        for type, nombre in self.croissance.items():
            composition[type] = composition.get(type, 0) + nombre * rang
        return dernier_instant + rang * self.intervalle, composition

    def prochaine(self):
        """(instant, composition) de la prochaine vague à venir."""
        return self.vague(self.lancees)

    def vagues_dues(self, temps):
        """Renvoie les compositions des vagues dont l'instant est atteint, et les marque lancées.

        Appelée à chaque pas de temps avec le temps écoulé depuis le début : si un gros pas
        de temps saute plusieurs vagues, elles sont toutes renvoyées, dans l'ordre.
        """
        dues = []
        while self.prochaine()[0] <= temps:
            dues.append(self.prochaine()[1])
            self.lancees += 1
        return dues
