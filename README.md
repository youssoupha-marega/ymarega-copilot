# Copilote de recherche

**Posez une question à un rapport de maîtrise de 60 pages. Le copilote cherche les passages utiles et vous montre la page.**

**[Essayer la démo](https://ymarega-copilot-54d75654c763.herokuapp.com/)** (la première ouverture peut prendre quelques secondes)

![Le copilote trouve un passage et ouvre la page du rapport](docs/demo.png)

## Le problème

Un rapport de recherche contient souvent la réponse, mais personne n'a le temps de lire 60 pages de statistiques. Et un assistant qui invente une réponse est pire que pas d'assistant.

Ce copilote n'invente pas de texte. Cinq réponses ont été préparées à l'avance ; pour le reste, il cite le rapport, ouvre la vraie page et prévient quand il n'est pas sûr.

## Le résultat

Mesuré sur 24 questions écrites avant les derniers réglages et jamais utilisées pour les faire :

| Ce qu'on vérifie | Résultat |
|---|---|
| La bonne page est parmi les 4 premiers passages | 12 / 16 |
| Le premier passage est le bon, et il n'hésite pas | 4 / 16 |
| Il prévient quand le rapport ne répond pas | 8 / 8 |

Et comparé à des méthodes plus simples, pour la bonne page parmi les 4 premiers passages :

| Questions | Mots communs | BM25 (recherche par mots classique) | Sens seul | Copilote |
|---|---|---|---|---|
| Réglage (32) | 27 | 26 | 28 | 32 |
| **Test (16)** | 11 | **12** | 9 | **12** |

À retenir :

- **Aucun gain n'est démontré sur le test.** Le copilote gagne sur les questions qui ont servi à le régler, puis fait égalité avec BM25 sur les nouvelles.
- Il hésite souvent, et se trompe parfois avec assurance. C'est pourquoi l'écran montre quatre passages et la vraie page.
- Les questions ont été écrites pour ce projet. De vraies questions de lecteurs seraient un meilleur test.

## Côté produit

- **Pour qui :** une personne curieuse du sujet, sans formation en statistique.
- **Choix :** cinq questions simples pour commencer, avec une réponse préparée à l'avance et présentée comme telle.
- **Preuve :** l'image de la page, parce que les formules et les tableaux se lisent mal une fois extraits.
- **Écarté :** la réponse rédigée par un modèle payant. Elle coûte à chaque question et peut inventer.

## Côté technique

```mermaid
flowchart LR
  PDF[Rapport PDF] --> P[152 passages] --> V[Vecteurs]
  Q[Question] --> S[Sens] --> N[Note de chaque passage]
  Q --> M[Mots importants] --> N
  V --> S
  N --> R{Note assez haute ?}
  R -->|oui| A[Passages et pages]
  R -->|non| D[Je ne suis pas sûr]
```

- **Sens :** un modèle de langue ouvert transforme chaque texte en vecteur. Deux phrases de sens proche ont des vecteurs proches.
- **Mots :** un bonus récompense les mots rares en commun. Les sigles du rapport (EFR, EAS…) sont reliés à leur forme longue.
- **Mémoire :** le modèle connaît plus de 50 langues. En gardant les 70 000 morceaux de mots les plus fréquents en alphabet latin, il passe d'environ 390 à 110 Mo en mémoire. Sur les questions de réglage, la qualité n'a pas baissé.
- **Coût :** aucune clé et aucun service payant pour répondre.

| Dossier | Contenu |
|---|---|
| `app.py` | l'écran |
| `copilote/` | la recherche |
| `evaluation/` | les 72 questions et la mesure |
| `outils/` | l'extraction du PDF et la réduction du modèle |

## Essayer chez soi

Avec Python 3.12 :

```bash
pip install -r requirements.txt
streamlit run app.py
```

Ou avec Docker :

```bash
docker build -t copilote . && docker run -p 8501:8501 copilote
```

Pour refaire la mesure : `python -m evaluation.evaluer`

## Limites

- Un seul document, en français.
- Le contenu des tableaux et des formules n'est pas cherchable ; il se voit sur l'image de la page.
- Une première série de 24 questions a servi à comparer les méthodes, puis a rejoint les questions de réglage. Le tableau ci-dessus vient d'une nouvelle série.

## Le rapport

*Échantillonnage par traçage de liens dans les populations à structure de blocs*, Youssoupha Marega, UQAM, 2023, sous la codirection de Mamadou Yauck et de Marie-Hélène Descary.

## Licences

- Code : MIT.
- Modèle de langue : Apache 2.0. Origine et modification dans [modele/NOTICE.md](modele/NOTICE.md).
- Rapport : droits réservés à son auteur.

[Site de l'auteur](https://www.youssouphamarega.com) · [GitHub](https://github.com/youssoupha-marega)
