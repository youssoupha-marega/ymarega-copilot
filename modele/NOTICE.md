# Origine du modèle

- Modèle d'origine : [sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2](https://huggingface.co/sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2), licence Apache 2.0.
- Version ONNX compressée : [Xenova/paraphrase-multilingual-MiniLM-L12-v2](https://huggingface.co/Xenova/paraphrase-multilingual-MiniLM-L12-v2), révision `2c4055b12046f11709e9df2c122e59ffbdc2f900`.
- Modification faite ici : `model.onnx` et `tokenizer.json` ne gardent que 70 001 morceaux de mots. Voir `outils/alleger_modele.py`.

Ces fichiers restent sous licence Apache 2.0, dont le texte est dans `LICENSE`.
