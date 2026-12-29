"""Mesure la recherche sur les questions d'évaluation : python -m evaluation.evaluer"""

import json
from collections import Counter
from pathlib import Path

import numpy as np

from copilote.recherche import SEUIL, charger, mots

ICI = Path(__file__).parent


def bm25(moteur, question: str, k1: float = 1.5, b: float = 0.75) -> np.ndarray:
    """Recherche par mots classique : la référence sérieuse à battre."""
    comptes = [Counter(mots(p["texte"])) for p in moteur.passages]
    longueurs = np.array([sum(c.values()) for c in comptes])
    normes = k1 * (1 - b + b * longueurs / longueurs.mean())
    notes = np.zeros(len(comptes))
    for mot in set(mots(question)):
        f = np.array([c[mot] for c in comptes])
        notes += moteur.poids(mot) * f * (k1 + 1) / (f + normes)
    return notes


def mesurer(moteur, questions: list[dict]) -> dict:
    avec = [q for q in questions if q["pages"]]
    sans = [q for q in questions if not q["pages"]]
    pages = [p["page"] for p in moteur.passages]

    def meilleures(notes):
        return [pages[i] for i in np.argsort(-notes, kind="stable")[:4] if notes[i] > 0]

    def mots_communs(q):
        return np.array([len(set(mots(q)) & m) for m in moteur.mots], dtype=float)

    def bonnes(methode):
        return sum(bool(set(methode(q["question"])) & set(q["pages"])) for q in avec)

    trouves = {q["question"]: moteur.chercher(q["question"]) for q in questions}
    ecarts = []
    for q in questions:
        r = trouves[q["question"]]
        bonne = bool({x.page for x in r} & set(q["pages"])) if q["pages"] else True
        if not bonne or (r[0].score >= SEUIL) != bool(q["pages"]):
            ecarts.append((round(r[0].score, 2), q["question"], [x.page for x in r]))
    return {
        "avec": len(avec),
        "sans": len(sans),
        "mots communs": bonnes(lambda q: meilleures(mots_communs(q))),
        "BM25": bonnes(lambda q: meilleures(bm25(moteur, q))),
        "sens seul": bonnes(lambda q: meilleures(moteur.vecteurs @ moteur.encoder(q))),
        "copilote": bonnes(lambda q: [r.page for r in trouves[q]]),
        "premier": sum(trouves[q["question"]][0].page in q["pages"] for q in avec),
        "repond": sum(trouves[q["question"]][0].score >= SEUIL for q in avec),
        "d'emblée": sum(
            trouves[q["question"]][0].score >= SEUIL
            and trouves[q["question"]][0].page in q["pages"]
            for q in avec
        ),
        "refuse": sum(trouves[q["question"]][0].score < SEUIL for q in sans),
        "ecarts": ecarts,
    }


if __name__ == "__main__":
    toutes = json.loads((ICI / "questions.json").read_text(encoding="utf-8"))
    moteur = charger()
    for groupe in ("reglage", "test"):
        b = mesurer(moteur, [q for q in toutes if q["groupe"] == groupe])
        print(f"\n{groupe} : {b['avec']} questions avec réponse, {b['sans']} sans réponse")
        print("  Bonne page parmi les 4 premiers passages")
        for methode in ("mots communs", "BM25", "sens seul", "copilote"):
            print(f"    {methode:14} {b[methode]}/{b['avec']}")
        print(f"  Bonne page dès le premier passage  {b['premier']}/{b['avec']}")
        print(f"  Premier passage bon, sans hésiter  {b["d'emblée"]}/{b['avec']}")
        print(f"  Répond quand le rapport répond     {b['repond']}/{b['avec']}")
        print(f"  Refuse quand il ne répond pas      {b['refuse']}/{b['sans']}")
        for ecart in b["ecarts"]:
            print("  À revoir :", *ecart)
