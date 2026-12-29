"""Réduit un modèle multilingue ouvert au vocabulaire utile en français.

Le modèle d'origine connaît 250 000 morceaux de mots dans plus de 50 langues. On garde
les plus fréquents écrits en alphabet latin : la mémoire baisse, les calculs restent les mêmes.

Usage : python -m outils.alleger_modele
"""

import json
import re
import sys
import urllib.request
from pathlib import Path

import numpy as np
import onnx
from onnx import numpy_helper

SOURCE = (
    "https://huggingface.co/Xenova/paraphrase-multilingual-MiniLM-L12-v2/resolve/"
    "2c4055b12046f11709e9df2c122e59ffbdc2f900"
)
RACINE = Path(__file__).parent.parent
ORIGINE, SORTIE = RACINE / "modele_origine", RACINE / "modele"
TABLE = "embeddings.word_embeddings.weight_quantized"
LATIN = re.compile(r"[▁\u0020-\u024f\u0370-\u03ff\u2010-\u203a\u2200-\u22ff]+")


def telecharger() -> None:
    ORIGINE.mkdir(exist_ok=True)
    for nom, chemin in (
        ("model.onnx", "onnx/model_quantized.onnx"),
        ("tokenizer.json", "tokenizer.json"),
    ):
        if not (ORIGINE / nom).exists():
            urllib.request.urlretrieve(f"{SOURCE}/{chemin}", ORIGINE / nom)


def alleger(nombre: int, sortie: Path = SORTIE) -> None:
    sortie.mkdir(exist_ok=True)
    decoupeur = json.loads((ORIGINE / "tokenizer.json").read_text(encoding="utf-8"))
    vocabulaire = decoupeur["model"]["vocab"]
    speciaux = {j["id"] for j in decoupeur["added_tokens"]}
    # Le vocabulaire est rangé du plus fréquent au plus rare.
    gardes = [i for i, (m, _) in enumerate(vocabulaire) if i in speciaux or LATIN.fullmatch(m)]
    gardes = sorted(set(gardes[:nombre]) | speciaux)
    nouveau = {ancien: i for i, ancien in enumerate(gardes)}

    decoupeur["model"]["vocab"] = [vocabulaire[i] for i in gardes]
    decoupeur["model"]["unk_id"] = nouveau[decoupeur["model"]["unk_id"]]
    for jeton in decoupeur["added_tokens"]:
        jeton["id"] = nouveau[jeton["id"]]
    for jeton in decoupeur["post_processor"].get("special_tokens", {}).values():
        jeton["ids"] = [nouveau[i] for i in jeton["ids"]]
    texte = json.dumps(decoupeur, ensure_ascii=False, separators=(",", ":"))
    (sortie / "tokenizer.json").write_text(texte, encoding="utf-8", newline="\n")

    modele = onnx.load(ORIGINE / "model.onnx")
    table = next(t for t in modele.graph.initializer if t.name == TABLE)
    reduite = np.ascontiguousarray(numpy_helper.to_array(table)[gardes])
    table.CopyFrom(numpy_helper.from_array(reduite, TABLE))
    onnx.save(modele, sortie / "model.onnx")
    print(len(gardes), "morceaux de mots gardés")


if __name__ == "__main__":
    telecharger()
    alleger(int(sys.argv[1]) if len(sys.argv) > 1 else 70_000)
