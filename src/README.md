# Assistant RAG sur les aides étudiantes

Assistant qui répond aux questions sur les bourses et aides étudiantes **uniquement à partir de documents**, et cite ses sources.

## Principe (RAG)

1. **Chercher** : les documents sont découpés en chunks, transformés en embeddings, et on retrouve les 3 passages les plus proches de la question.
2. **Répondre** : un modèle de langage (Claude Haiku) rédige la réponse à partir de ces passages seulement, avec la source entre crochets. S'il ne trouve pas, il le dit.

## Données

4 pages de service-public.fr sur les bourses et aides étudiantes, copiées le **3 décembre 2026** (vérifiées par le site le 25 septembre 2026) : bourses, aides, cumul, vacances d'été. Les montants peuvent changer : vérifier sur service-public.fr.

## Démarche

- Nettoyage du texte (retrait des menus et liens de fin de page).
- Découpage en chunks de 800 caractères avec chevauchement de 150.
- Embeddings gratuits `paraphrase-multilingual-MiniLM-L12-v2`.
- Recherche par similarité cosinus, top 3.
- Évaluation sur 12 questions.

## Résultats

| Étape | Questions correctes |
|---|---|
| Avant correction | 11 / 12 |
| Après réécriture du tableau en phrases | 12 / 12 |

**Échec trouvé :** « Quel est l'âge maximum pour une aide d'urgence ? ». L'information (35 ans) était dans le texte, mais le tableau est écrit un champ par ligne, donc le bon passage n'était pas retrouvé et l'assistant répondait « je ne trouve pas ». Après avoir réécrit les lignes concernées en phrases complètes (`data/aides_phrases.txt`), il répond 35 ans avec la bonne source.

**Refus :** sur les questions absentes des documents (billet de train, échelon 12 qui n'existe pas), l'assistant a refusé au lieu d'inventer.

![Application](images/app.png)

## Limites

- 12 questions seulement, et le jeu de test a été ajusté après avoir vu l'échec : le 12/12 n'est pas un test neuf.
- Seules 2 lignes du tableau des aides ont été réécrites en phrases.
- La recherche classe parfois un mauvais passage en premier (ex. âge de la bourse devant l'aide d'urgence) ; le modèle l'ignore, mais ce n'est pas garanti.
- La métrique automatique vérifie la présence d'un texte, pas l'exactitude complète ; certaines réponses ont été relues à la main.
- Corpus de 4 pages : l'assistant ne connaît rien d'autre.

## Pistes

- Réécrire tous les tableaux en phrases.
- Découper par paragraphes plutôt que par caractères.
- Jeu de test plus large, fait avant les corrections.

## Lancer le projet

```bash
git clone https://github.com/fat825/rag-assistant.git
cd rag-assistant
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

Crée un fichier `.env` à la racine avec ta clé : `ANTHROPIC_API_KEY=...` (ne jamais la publier).

```bash
python src/rag.py
python -m streamlit run src/app.py
```

## Structure

| Fichier | Rôle |
|---|---|
| `src/rag.py` | nettoyage, découpage, recherche, réponse |
| `src/app.py` | interface Streamlit |
| `notebooks/01_rag.ipynb` | exploration et évaluation |
| `data/` | textes de service-public.fr |