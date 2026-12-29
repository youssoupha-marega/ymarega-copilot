import json
from pathlib import Path

import numpy as np
import pytest
from streamlit.testing.v1 import AppTest

from copilote.exemples import EXEMPLES
from copilote.recherche import DATA, SEUIL, charger, mots, phrase_cle
from evaluation.evaluer import mesurer

RACINE = Path(__file__).parent.parent


@pytest.fixture(scope="session")
def moteur():
    return charger()


def test_un_sigle_et_sa_forme_longue_se_rejoignent():
    assert set(mots("EFR")) <= set(mots("l’échantillonnage fondé sur les répondants"))


def test_chaque_passage_a_son_vecteur_et_sa_page(moteur):
    assert len(moteur.passages) == len(moteur.vecteurs)
    assert np.allclose(np.linalg.norm(moteur.vecteurs, axis=1), 1, atol=1e-3)
    for p in moteur.passages:
        assert (DATA / "pages" / f"{p['page_pdf']}.webp").exists()


def test_les_vecteurs_correspondent_au_modele(moteur):
    for i in (0, 75, -1):
        assert moteur.encoder(moteur.passages[i]["texte"]) @ moteur.vecteurs[i] > 0.98


def test_repond_avec_la_bonne_page(moteur):
    premier = moteur.chercher("Quelles sont les limites des informateurs clés ?")[0]
    assert premier.score >= SEUIL and premier.page == "17"


@pytest.mark.parametrize("question", ["Quelle est la capitale du Canada ?", "???", "zzzz"])
def test_doute_hors_sujet(moteur, question):
    assert moteur.chercher(question)[0].score < SEUIL


def test_la_qualite_ne_baisse_pas(moteur):
    questions = json.loads((RACINE / "evaluation/questions.json").read_text(encoding="utf-8"))
    bilan = mesurer(moteur, [q for q in questions if q["groupe"] == "test"])
    assert bilan["copilote"] >= 11
    assert bilan["refuse"] >= 7


def test_phrase_cle_ne_perd_rien():
    texte = "Une phrase. Les coupons sont numérotés. Une autre."
    avant, cle, apres = phrase_cle(texte, "À quoi servent les coupons ?")
    assert cle == "Les coupons sont numérotés."
    assert f"{avant} {cle} {apres}" == texte


def ecran(question=""):
    app = AppTest.from_file(str(RACINE / "app.py"), default_timeout=30).run()
    if question:
        app.text_input[0].set_value(question).run()
    assert not app.exception
    return app


def test_ecran_exemples():
    app = ecran()
    for i, (reponse, _) in enumerate(EXEMPLES.values()):
        app.button[i].click().run()
        assert not app.exception
        assert app.success[0].value == reponse


def test_ecran_reponse_et_doute():
    assert (
        ecran("Qu'est-ce qu'une matrice d'adjacence ?").subheader[0].value
        == "Passages les plus proches"
    )
    assert ecran("Quelle est la capitale du Canada ?").warning


def test_l_exemple_propose_fonctionne(moteur):
    propose = ecran().text_input[0].placeholder.removeprefix("Exemple : ")
    premier = moteur.chercher(propose)[0]
    assert premier.score >= SEUIL and premier.page == "1"


def test_ecran_n_execute_pas_la_question():
    app = ecran("<script>alert(1)</script> homophilie")
    assert all("<script>" not in m.value for m in app.markdown)
