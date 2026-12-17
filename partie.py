"""Classe Partie (issues #5, #10, #13, #14 et #15), indépendante de Pygame.

Partie possède les joueurs, les tours et les troupes, fait avancer le temps
et détecte la fin de partie. L'interface (interface.py) se contente de la lire.
"""
from math import hypot

from config import (
    LARGEUR, HAUTEUR_ARENE, MILIEU, TAILLE_TOUR, MARGE_TOUR, NB_TOURS,
    JOUEUR, ADVERSAIRE, COULEURS_JOUEUR, TROUPES, PORTEE, COUPS_PAR_SECONDE,
)
from joueur import Joueur
from tour import Tour
from troupe import Troupe
from vagues import Vagues, placement

EN_COURS = "en_cours"
TERMINEE = "terminee"

# Causes de refus d'un déploiement (issue #12) et message court à afficher au joueur.
REFUS_PARTIE_TERMINEE = "partie_terminee"
REFUS_AUCUNE_TROUPE = "aucune_troupe"
REFUS_HORS_ARENE = "hors_arene"
REFUS_CAMP_ADVERSE = "camp_adverse"
REFUS_ELIXIR = "elixir_insuffisant"

MESSAGES_REFUS = {
    REFUS_PARTIE_TERMINEE: "La partie est terminée",
    REFUS_AUCUNE_TROUPE: "Choisis une troupe",
    REFUS_HORS_ARENE: "Pose la troupe dans l'arène",
    REFUS_CAMP_ADVERSE: "Pose la troupe dans ton camp",
    REFUS_ELIXIR: "Pas assez d'élixir",
}


class DeploiementRefuse(ValueError):
    """Une pose de troupe est refusée.

    `raison` est un code (REFUS_...) pour tester la cause ; `message` est le texte court
    que l'interface peut afficher tel quel. C'est une ValueError : l'ancien code qui
    attrape ValueError continue de marcher.
    """

    def __init__(self, raison):
        self.raison = raison
        self.message = MESSAGES_REFUS[raison]
        super().__init__(self.message)


class Partie:
    """État de la partie : joueurs, tours, troupes, temps, phase et gagnant."""

    def __init__(self):
        self.joueurs = {
            JOUEUR: Joueur(JOUEUR, "Joueur", COULEURS_JOUEUR[JOUEUR]),
            ADVERSAIRE: Joueur(ADVERSAIRE, "Ordinateur", COULEURS_JOUEUR[ADVERSAIRE]),
        }
        self.tours = []        # les six tours
        self.troupes = []      # troupes en jeu
        self.temps = 0.0       # secondes écoulées depuis le début
        self.phase = EN_COURS
        self.gagnant = None    # id du joueur gagnant, None tant que la partie dure
        self._prochain_id = 0  # compteur pour des identifiants uniques
        self.vagues = Vagues() # calendrier des vagues ennemies
        self._creer_tours()

    def nouvel_id(self):
        """Donne un identifiant unique (tours et troupes partagent le même compteur)."""
        self._prochain_id += 1
        return self._prochain_id - 1

    def ajouter_troupe(self, joueur_id, type, x, y):
        """Ajoute une troupe SANS payer (vagues ennemies : l'adversaire n'a pas d'élixir).

        Pour le joueur, utiliser poser_troupe(), qui valide la zone et débite l'élixir.
        """
        troupe = Troupe(self.nouvel_id(), joueur_id, type, x, y)
        self.troupes.append(troupe)
        self.joueurs[joueur_id].troupes_ids.append(troupe.id)
        return troupe

    def _creer_tours(self):
        """Place NB_TOURS tours par camp : joueur en haut, adversaire en bas."""
        colonnes = [LARGEUR * (i + 1) // (NB_TOURS + 1) for i in range(NB_TOURS)]
        y_par_joueur = {
            JOUEUR: MARGE_TOUR + TAILLE_TOUR // 2,
            ADVERSAIRE: HAUTEUR_ARENE - MARGE_TOUR - TAILLE_TOUR // 2,
        }
        for joueur_id, y in y_par_joueur.items():
            for x in colonnes:
                tour = Tour(self.nouvel_id(), joueur_id, x, y)
                self.tours.append(tour)
                self.joueurs[joueur_id].tours_ids.append(tour.id)

    def tours_de(self, joueur_id):
        """Renvoie les tours (vivantes ou détruites) du joueur `joueur_id`."""
        return [t for t in self.tours if t.joueur_id == joueur_id]

    def verifier_deploiement(self, joueur_id, type, x, y):
        """Vérifie qu'on peut poser une troupe `type` en (x, y) ; sinon lève DeploiementRefuse.

        Ne change JAMAIS l'état de la partie. Contrôles, dans cet ordre : partie en cours,
        troupe choisie, clic dans l'arène, clic dans son propre camp, élixir suffisant.
        """
        if self.terminee:
            raise DeploiementRefuse(REFUS_PARTIE_TERMINEE)
        if type not in TROUPES:
            raise DeploiementRefuse(REFUS_AUCUNE_TROUPE)
        if not (0 <= x <= LARGEUR and 0 <= y < HAUTEUR_ARENE):
            raise DeploiementRefuse(REFUS_HORS_ARENE)
        # le joueur occupe la moitié haute (y < MILIEU), l'adversaire la moitié basse
        dans_son_camp = y < MILIEU if joueur_id == JOUEUR else y >= MILIEU
        if not dans_son_camp:
            raise DeploiementRefuse(REFUS_CAMP_ADVERSE)
        if not self.joueurs[joueur_id].peut_payer(TROUPES[type]["cout"]):
            raise DeploiementRefuse(REFUS_ELIXIR)

    def poser_troupe(self, joueur_id, type, x, y):
        """Pose une troupe et débite son coût d'élixir, une seule fois, après validation.

        Tout est vérifié AVANT de payer : si la pose est refusée (DeploiementRefuse, qui est
        une ValueError), aucun élixir n'est retiré et aucune troupe n'est créée.
        """
        self.verifier_deploiement(joueur_id, type, x, y)
        self.joueurs[joueur_id].depenser(TROUPES[type]["cout"])   # validé juste avant : ne peut plus échouer
        return self.ajouter_troupe(joueur_id, type, x, y)

    @property
    def terminee(self):
        """True une fois la partie finie (un camp a perdu ses trois tours)."""
        return self.phase == TERMINEE

    def mettre_a_jour(self, dt):
        """Fait avancer la partie de `dt` secondes (sans effet une fois la partie terminée).

        Ordre d'un pas de temps : élixir, vagues, ciblage, mouvement, combat,
        nettoyage des unités mortes, victoire.
        """
        if dt < 0:
            raise ValueError("dt ne peut pas être négatif")
        if self.terminee:
            return
        self.temps += dt
        self._recharger_elixir(dt)
        self._lancer_vagues(dt)
        self._cibler_troupes()
        self._deplacer_troupes(dt)
        self._resoudre_combats(dt)
        self._nettoyer_unites_mortes()
        self.verifier_victoire()

    def _recharger_elixir(self, dt):
        """Ajoute à chaque joueur l'élixir produit pendant `dt` secondes (plafonné à 10)."""
        for joueur in self.joueurs.values():
            joueur.recharger_elixir(dt)

    def _lancer_vagues(self, dt):
        """Fait apparaître chaque vague ennemie dont l'heure est arrivée (issue #16)."""
        for composition in self.vagues.vagues_dues(self.temps):
            for type, x, y in placement(composition):
                self.ajouter_troupe(ADVERSAIRE, type, x, y)

    def _cibler_troupes(self):
        """Attribue à chaque troupe vivante l'unité ennemie vivante la plus proche."""
        unites_vivantes = [
            unite for unite in self.troupes + self.tours if unite.vivante
        ]
        for troupe in self.troupes:
            if not troupe.vivante:
                troupe.cible = None
                continue
            ennemis = [
                unite for unite in unites_vivantes
                if unite.joueur_id != troupe.joueur_id
            ]
            troupe.cible = min(
                ennemis,
                key=lambda unite: hypot(unite.x - troupe.x, unite.y - troupe.y),
                default=None,
            )

    def _cible_ennemie_valide(self, troupe, cible):
        """Indique si la cible est une unité présente, vivante et adverse."""
        return (
            cible is not None
            and cible.vivante
            and cible.joueur_id != troupe.joueur_id
            and (cible in self.troupes or cible in self.tours)
        )

    def _deplacer_troupes(self, dt):
        """Déplace les troupes vivantes vers leur cible vivante."""
        for troupe in self.troupes:
            if self._cible_ennemie_valide(troupe, troupe.cible):
                troupe.deplacer_vers(troupe.cible, dt)

    def _resoudre_combats(self, dt):
        """Fait attaquer à cadence fixe les troupes à portée de leur cible."""
        if dt < 0:
            raise ValueError("dt ne peut pas être négatif")
        intervalle_attaque = 1 / COUPS_PAR_SECONDE
        vivantes_avant = {
            unite.id for unite in self.troupes + self.tours if unite.vivante
        }
        attaques = []
        for troupe in self.troupes:
            cible = troupe.cible
            if troupe.id not in vivantes_avant:
                continue
            if not self._cible_ennemie_valide(troupe, cible):
                continue
            # petite marge : les calculs à virgule donnent parfois 24.000000000000004 au lieu de 24,
            # et la troupe restait collée à sa cible sans jamais frapper
            if hypot(cible.x - troupe.x, cible.y - troupe.y) > PORTEE + 1e-9:
                continue

            troupe.temps_depuis_derniere_attaque += dt
            nombre_attaques = 0
            while troupe.temps_depuis_derniere_attaque + 1e-12 >= intervalle_attaque:
                troupe.temps_depuis_derniere_attaque = max(
                    0.0, troupe.temps_depuis_derniere_attaque - intervalle_attaque
                )
                nombre_attaques += 1
            if nombre_attaques:
                attaques.append((troupe, cible, nombre_attaques))

        # Les coups du même pas sont résolus ensemble afin qu'un duel soit loyal :
        # une unité peut contre-attaquer avant qu'une unité tombée soit nettoyée.
        for attaquant, cible, nombre in attaques:
            if (
                attaquant.id in vivantes_avant
                and cible.id in vivantes_avant
            ):
                cible.recevoir_degats(attaquant.degats * nombre)

    def _nettoyer_unites_mortes(self):
        """Retire les troupes mortes et efface les cibles devenues invalides."""
        troupes_mortes = [troupe for troupe in self.troupes if not troupe.vivante]
        ids_morts = {troupe.id for troupe in troupes_mortes}
        self.troupes = [troupe for troupe in self.troupes if troupe.vivante]
        for joueur in self.joueurs.values():
            joueur.troupes_ids = [
                troupe_id for troupe_id in joueur.troupes_ids
                if troupe_id not in ids_morts
            ]
        for troupe in self.troupes:
            if not self._cible_ennemie_valide(troupe, troupe.cible):
                troupe.cible = None

    def verifier_victoire(self):
        """Termine la partie dès que les trois tours d'un camp sont détruites (issue #17).

        Appelée à chaque mise à jour. Une fois la partie terminée, le gagnant ne change plus.
        Si les deux camps perdent toutes leurs tours dans le même pas de temps, le joueur l'emporte.
        """
        if self.terminee:
            return
        for joueur_id, adversaire_id in ((JOUEUR, ADVERSAIRE), (ADVERSAIRE, JOUEUR)):
            if not any(t.vivante for t in self.tours_de(adversaire_id)):
                self.phase = TERMINEE
                self.gagnant = joueur_id
                return
