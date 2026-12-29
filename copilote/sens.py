"""Transforme un texte en vecteur : deux phrases de sens proche ont des vecteurs proches."""

from pathlib import Path

import numpy as np
import onnxruntime as ort
from tokenizers import Tokenizer

DOSSIER = Path(__file__).parent.parent / "modele"


class Encodeur:
    def __init__(self, dossier: Path = DOSSIER):
        options = ort.SessionOptions()
        options.intra_op_num_threads = 1
        options.enable_cpu_mem_arena = False  # tient dans un petit serveur
        self.session = ort.InferenceSession(
            dossier / "model.onnx", options, providers=["CPUExecutionProvider"]
        )
        self.entrees = {e.name for e in self.session.get_inputs()}
        self.decoupeur = Tokenizer.from_file(str(dossier / "tokenizer.json"))
        self.decoupeur.no_padding()
        self.decoupeur.enable_truncation(256)

    def encoder(self, texte: str) -> np.ndarray:
        code = self.decoupeur.encode(texte)
        valeurs = {
            "input_ids": code.ids,
            "attention_mask": code.attention_mask,
            "token_type_ids": code.type_ids,
        }
        valeurs = {n: np.array([v], dtype=np.int64) for n, v in valeurs.items()}
        sortie = self.session.run(None, {n: v for n, v in valeurs.items() if n in self.entrees})[0]
        vecteur = sortie[0].mean(axis=0)
        return (vecteur / np.linalg.norm(vecteur)).astype(np.float32)
