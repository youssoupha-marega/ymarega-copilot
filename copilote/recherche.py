"""Recherche des passages du rapport, sans service extérieur ni clé."""

import json
import math
import re
import unicodedata
from collections import Counter
from dataclasses import dataclass
from functools import cache
from pathlib import Path

import numpy as np
from snowballstemmer import stemmer

from copilote.sens import Encodeur

DATA = Path(__file__).parent.parent / "data"

# Choisis sur les 48 questions de réglage, jamais sur les questions de test.
POIDS_MOTS = 0.3
SEUIL = 0.64

VIDES = set(
    """a ai alors au aussi autre autres aux avec avoir c ca ce cela ces cet cette ceux chaque comme
    comment d dans de des deux donc dont du elle elles en encore entre est et etaient etait etant
    etc ete etre eu fait faire faut ici il ils j je l la le les leur leurs lors lorsque lui m ma
    mais me meme mes moi mon n ne nos notre nous on ont ou par parmi pas pendant peut peuvent plus
    pour pourquoi pouvons qu quand que quel quelle quelles quels qui quoi s sa sans se selon ses
    si soit son sont sur t ta te tes ton tous tout toute toutes tres tu un une vers votre vous y
    veut dire signifie appelle combien donne donner explique expliquer utilise utiliser faites
    rapport etude chapitre section figure tableau youssoupha marega""".split()
)

# Les sigles du rapport et leur forme longue désignent la même chose.
SIGLES = {
    r"echantillonnage fonde sur les repondants": "efr",
    r"echantillonnage aleatoire des sommets": "eas",
    r"echantillonnage en boule de neige|boule de neige": "ebn",
    r"population a structure de blocs|populations a structure de blocs": "psb",
}

_racine = stemmer("french")


def simplifier(texte: str) -> str:
    texte = texte.lower().replace("’", "'").replace("œ", "oe")
    texte = unicodedata.normalize("NFD", texte)
    return "".join(c for c in texte if unicodedata.category(c) != "Mn")


@cache
def racine(mot: str) -> str:
    return _racine.stemWord(mot)


def mots(texte: str) -> list[str]:
    texte = simplifier(texte)
    for forme, sigle in SIGLES.items():
        texte = re.sub(forme, lambda m, s=sigle: f"{m[0]} {s}", texte)
    bruts = re.findall(r"[a-z]+\d*|\d+(?:[.,]\d+)?", texte)
    return [racine(m) for m in bruts if m not in VIDES and (len(m) > 1 or m.isdigit())]


@dataclass(frozen=True)
class Resultat:
    page: str
    page_pdf: int
    texte: str
    score: float


class Moteur:
    """Classe les passages selon leur sens, avec un bonus pour les mots importants en commun."""

    def __init__(self, passages: list[dict], vecteurs: np.ndarray, encoder):
        self.passages, self.vecteurs, self.encoder = passages, vecteurs, encoder
        self.mots = [set(mots(p["texte"])) for p in passages]
        self.presence = Counter(m for ensemble in self.mots for m in ensemble)

    def poids(self, mot: str) -> float:
        """Un mot rare dans le rapport compte davantage."""
        n = self.presence[mot]
        return math.log(1 + (len(self.passages) - n + 0.5) / (n + 0.5))

    def couvertures(self, question: str) -> np.ndarray:
        """Part des mots importants de la question présents dans chaque passage."""
        cherches = set(mots(question))
        total = sum(map(self.poids, cherches)) or 1
        return np.array([sum(map(self.poids, cherches & m)) / total for m in self.mots])

    def chercher(self, question: str, k: int = 4) -> list[Resultat]:
        sens = self.vecteurs @ self.encoder(question)
        scores = sens + POIDS_MOTS * self.couvertures(question)
        return [
            Resultat(p["page"], p["page_pdf"], p["texte"], float(scores[i]))
            for i in np.argsort(-scores)[:k]
            for p in [self.passages[i]]
        ]


def charger() -> Moteur:
    passages = json.loads((DATA / "passages.json").read_text(encoding="utf-8"))
    return Moteur(passages, np.load(DATA / "vecteurs.npy"), Encodeur().encoder)


def phrase_cle(texte: str, question: str) -> tuple[str, str, str]:
    """Isole la phrase qui partage le plus de mots avec la question."""
    phrases = re.split(r"(?<=[.;?!])\s+(?=[«A-ZÀ-Ý—])", texte)
    cherches = set(mots(question))
    i = max(range(len(phrases)), key=lambda n: len(cherches & set(mots(phrases[n]))))
    return " ".join(phrases[:i]), phrases[i], " ".join(phrases[i + 1 :])
