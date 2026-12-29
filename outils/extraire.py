"""Transforme le rapport PDF en passages cherchables et en images de pages.

À relancer seulement si le PDF change : python -m outils.extraire
"""

import json
import re
from pathlib import Path

import numpy as np
import pypdfium2 as pdfium
from PIL import ImageOps

from copilote.sens import Encodeur

DATA = Path(__file__).parent.parent / "data"
PDF = DATA / "rapport.pdf"
DECALAGE = 12  # la page 1 du rapport est la 13e page du PDF
PAGE_RESUME = 11
DERNIERE_PAGE = 57  # les références qui suivent ne répondent à aucune question
TAILLE = 550
PREFIXES = {"sous", "sur", "non", "intra", "inter", "co", "peut", "pré"}


def est_du_texte(ligne: str) -> bool:
    """Écarte les restes de formules, de figures et de tableaux."""
    mots = re.findall(r"[^\W\d_]{3,}", ligne)
    return len(mots) >= 2 and sum(map(len, mots)) >= 0.45 * len(ligne.replace(" ", ""))


def nettoyer(texte: str) -> str:
    texte = re.sub(r"[\ufffe\x02\xad]\s*", "-\n", texte).replace("\x11", "")
    gardees = []
    for ligne in map(str.strip, texte.splitlines()):
        suite_de_mot = gardees and re.search(r"\w-$", gardees[-1]) and re.match(r"[a-zà-ÿ]", ligne)
        if est_du_texte(ligne) or suite_de_mot:
            gardees.append(ligne)
    texte = "\n".join(gardees)

    def recoller(m):
        return m[1] + ("-" if m[1].lower() in PREFIXES else "") + m[2]

    texte = re.sub(r"(\w+)-\n(\w+)", recoller, texte)
    return re.sub(r"\s+", " ", texte).strip()


def decouper(texte: str, taille: int = TAILLE) -> list[str]:
    """Regroupe des phrases entières ; la dernière phrase est répétée au début du suivant."""
    phrases = re.split(r"(?<=[.;:?!])\s+(?=[«\"A-ZÀ-Ý0-9—])", texte)
    passages, courant = [], []
    for phrase in phrases:
        if courant and len(" ".join([*courant, phrase])) > taille:
            passages.append(" ".join(courant))
            courant = courant[-1:] if len(courant[-1]) < taille / 2 else []
        courant.append(phrase)
    if courant:
        passages.append(" ".join(courant))
    return [p for p in passages if len(p) > 60]


def extraire() -> list[dict]:
    pdf = pdfium.PdfDocument(PDF)
    (DATA / "pages").mkdir(exist_ok=True)
    passages = []
    for numero in [PAGE_RESUME, *range(DECALAGE + 1, DERNIERE_PAGE + 1)]:
        etiquette = "résumé" if numero == PAGE_RESUME else str(numero - DECALAGE)
        page = pdf[numero - 1]
        image = page.render(scale=1.5).to_pil().convert("L")
        gauche, haut, droite, bas = ImageOps.invert(image).getbbox() or (0, 0, *image.size)
        image = image.crop((max(gauche - 30, 0), max(haut - 30, 0), droite + 30, bas + 30))
        image.save(DATA / "pages" / f"{numero}.webp", quality=70)
        for texte in decouper(nettoyer(page.get_textpage().get_text_range())):
            passages.append({"page": etiquette, "page_pdf": numero, "texte": texte})
    return passages


if __name__ == "__main__":
    resultat = extraire()
    sortie = json.dumps(resultat, ensure_ascii=False, indent=1)
    (DATA / "passages.json").write_text(sortie + "\n", encoding="utf-8", newline="\n")
    encodeur = Encodeur()
    np.save(DATA / "vecteurs.npy", np.stack([encodeur.encoder(p["texte"]) for p in resultat]))
    print(len(resultat), "passages")
