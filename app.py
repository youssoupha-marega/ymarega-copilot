import json

import streamlit as st

from copilote.exemples import EXEMPLES
from copilote.recherche import DATA, SEUIL, charger, phrase_cle

AUTEUR = "https://www.youssouphamarega.com"
CODE = "https://github.com/youssoupha-marega/ymarega-copilot"

st.set_page_config(page_title="Copilote de recherche", page_icon="📖", layout="centered")


@st.cache_resource(show_spinner="Ouverture du rapport…")
def moteur():
    return charger()


@st.cache_data
def pages_pdf() -> dict[str, int]:
    passages = json.loads((DATA / "passages.json").read_text(encoding="utf-8"))
    return {p["page"]: p["page_pdf"] for p in passages}


def nom_page(page: str) -> str:
    return "Résumé du rapport" if page == "résumé" else f"Page {page}"


def montrer_page(page: str, page_pdf: int) -> None:
    with st.expander(f"Voir la vraie page · {nom_page(page)}"):
        st.image(str(DATA / "pages" / f"{page_pdf}.webp"), width="stretch")


def montrer_passages(resultats, question: str) -> None:
    for resultat in resultats:
        with st.container(border=True):
            st.caption(nom_page(resultat.page))
            avant, cle, apres = phrase_cle(resultat.texte, question)
            # st.text n'interprète rien : le texte du rapport s'affiche tel quel.
            if avant:
                st.text(avant)
            with st.container(border=True):
                st.text(cle)
            if apres:
                st.text(apres)
            montrer_page(resultat.page, resultat.page_pdf)


def choisir(question: str) -> None:
    st.session_state.question = question


st.title("📖 Copilote de recherche")
st.markdown(
    "**Posez une question à un rapport de maîtrise de 60 pages. "
    "Le copilote cherche les passages utiles et vous montre la page.**"
)
# Une fois la question posée, la réponse doit tenir sur un écran de téléphone.
if not st.session_state.get("question"):
    st.markdown(
        "Comment enquêter auprès de personnes qui se cachent, comme des immigrants sans papiers ? "
        "Ce rapport teste une méthode : passer par leurs connaissances."
    )
    st.caption("Rapport de Youssoupha Marega, maîtrise en mathématiques, UQAM, 2023.")

with st.container(horizontal=True, gap="small"):
    for exemple in EXEMPLES:
        st.button(exemple, on_click=choisir, args=(exemple,))

question = st.text_input(
    "Ou écrivez votre question",
    key="question",
    max_chars=200,
    placeholder="Exemple : comment joindre des personnes qui se cachent ?",
).strip()

if question in EXEMPLES:
    reponse, pages = EXEMPLES[question]
    st.subheader("En bref")
    st.success(reponse)
    st.caption("Réponse préparée à l'avance, à vérifier dans les pages ci-dessous.")
    for page in pages:
        montrer_page(page, pages_pdf()[page])
elif question:
    resultats = moteur().chercher(question)
    if resultats[0].score >= SEUIL:
        st.subheader("Passages les plus proches")
        montrer_passages(resultats, question)
    else:
        st.subheader("Je ne suis pas sûr que le rapport réponde")
        st.warning(
            "Je préfère vous prévenir plutôt qu'inventer. "
            "La réponse est peut-être dans les passages les plus proches, ci-dessous."
        )
        with st.expander("Voir les passages les plus proches"):
            montrer_passages(resultats, question)

st.divider()
with st.expander("Peut-on lui faire confiance ?"):
    st.markdown(
        """
Le copilote **n'invente pas de texte** : il cite le rapport et montre la page.
Il se trompe parfois de passage : regardez toujours la page.

Sur 24 questions jamais utilisées pour le régler :

| Ce qu'on vérifie | Résultat |
|---|---|
| La bonne page est parmi les quatre premiers passages | 12 sur 16 |
| Le premier passage est le bon, et il n'hésite pas | 4 sur 16 |
| Il prévient quand le rapport ne répond pas | 8 sur 8 |

C'est un petit test, écrit pour ce projet. Il donne une idée, pas une garantie.
"""
    )
st.caption(f"[Code source]({CODE}) · [Site de l'auteur]({AUTEUR})")
