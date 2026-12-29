"""Réponses préparées à l'avance, en langage simple. L'écran les présente comme telles."""

EXEMPLES = {
    "De quoi parle ce rapport ?": (
        "Certaines personnes sont difficiles à joindre dans une enquête : par exemple, des "
        "immigrants sans papiers ou des utilisateurs de drogues. On demande alors aux "
        "participants d'inviter leurs connaissances. Le rapport vérifie si cette méthode permet "
        "de bien mesurer à quel point les gens se lient avec ceux qui leur ressemblent.",
        ["résumé", "1"],
    ),
    "Quelle est la conclusion ?": (
        "Inviter les connaissances des participants ne permet pas de bien mesurer à quel point "
        "les gens se lient avec ceux qui leur ressemblent. Dans toutes les simulations, "
        "l'estimation est faussée, car on voit seulement les liens entre la "
        "personne qui invite et la personne invitée. Les autres liens restent invisibles.",
        ["37", "33"],
    ),
    "C'est quoi l'homophilie ?": (
        "C'est la tendance à créer des liens avec des personnes qui nous ressemblent.",
        ["8", "24"],
    ),
    "Pourquoi utiliser des coupons ?": (
        "Chaque participant reçoit quelques coupons à donner à ses connaissances. Les numéros "
        "permettent de savoir qui a invité qui, et leur nombre limité évite qu'une seule "
        "personne remplisse l'échantillon.",
        ["19", "2"],
    ),
    "Quelle méthode fonctionne mieux ?": (
        "Dans les simulations, tirer des personnes au hasard et observer tous les liens "
        "entre elles donne une estimation juste. Mais il faut pouvoir tirer au hasard dans "
        "toute la population, ce qui est justement impossible quand elle est cachée.",
        ["34", "16"],
    ),
}
