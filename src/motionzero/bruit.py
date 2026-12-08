"""Alerte bruit : de 20 h à 8 h, un logo à gauche de l'écran quand le micro capte trop fort. Sans Qt : testable.

Le niveau va de 0 à 90 (20·log10 du RMS int16) : ce ne sont pas des décibels de sonomètre. Aucun son gardé.
"""
import math

THRESHOLD = 50            # niveau choisi par l'utilisateur après essai
FROM_H, TO_H = 20, 8


def level(rms):
    return 20 * math.log10(max(rms, 1.0))


def night(hour):
    return hour >= FROM_H or hour < TO_H


def too_loud(rms):
    """Un seul morceau de 30 ms suffit : les pics brefs comptent (mieux vaut une fausse alerte qu'un bruit raté)."""
    return level(rms) >= THRESHOLD
