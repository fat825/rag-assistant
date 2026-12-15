from pathlib import Path

import numpy as np
from dotenv import load_dotenv
import anthropic
from sentence_transformers import SentenceTransformer

RACINE = Path(__file__).resolve().parent.parent
load_dotenv(RACINE / ".env")

MARQUEURS = [
    "Voir aussi",
    "Services en ligne et formulaires",
    "Textes de référence",
    "Textes de loi et références",
    "Vous souhaitez être accompagné",
    "Questions ? Réponses !",
]

CONSIGNE = (
    "Tu es un assistant qui répond aux questions des étudiants. "
    "Réponds UNIQUEMENT à partir des passages fournis. "
    "Cite la source entre crochets après chaque information. "
    "Si les passages ne contiennent pas la réponse, dis : "
    "« Je ne trouve pas cette information dans les documents. » "
    "N'invente rien."
)


def nettoyer(texte):
    for marqueur in MARQUEURS:
        if marqueur in texte:
            texte = texte.split(marqueur)[0]
    return texte.strip()


def decouper(texte, taille=800, chevauchement=150):
    chunks = []
    debut = 0
    while debut < len(texte):
        fin = debut + taille
        chunks.append(texte[debut:fin])
        debut = fin - chevauchement
    return chunks


class Assistant:
    def __init__(self, dossier_data=None):
        dossier = Path(dossier_data) if dossier_data else RACINE / "data"
        self.modele_emb = SentenceTransformer("paraphrase-multilingual-MiniLM-L12-v2")
        self.client = anthropic.Anthropic()

        self.chunks = []
        for fichier in sorted(dossier.glob("*.txt")):
            texte = nettoyer(fichier.read_text(encoding="utf-8"))
            for i, morceau in enumerate(decouper(texte)):
                self.chunks.append(
                    {"source": fichier.name, "numero": i, "texte": morceau}
                )
        self.embeddings = self.modele_emb.encode([c["texte"] for c in self.chunks])

    def rechercher(self, question, k=3):
        emb_q = self.modele_emb.encode([question])[0]
        scores = self.embeddings @ emb_q / (
            np.linalg.norm(self.embeddings, axis=1) * np.linalg.norm(emb_q)
        )
        meilleurs = np.argsort(scores)[::-1][:k]
        return [(self.chunks[i], round(float(scores[i]), 3)) for i in meilleurs]

    def repondre(self, question, k=3):
        passages = self.rechercher(question, k)
        contexte = ""
        for chunk, _ in passages:
            contexte += (
                f"[Source : {chunk['source']}, chunk {chunk['numero']}]\n"
                f"{chunk['texte']}\n\n"
            )
        reponse = self.client.messages.create(
            model="claude-haiku-4-5",
            max_tokens=500,
            system=CONSIGNE,
            messages=[{
                "role": "user",
                "content": f"Passages :\n{contexte}\nQuestion : {question}",
            }],
        )
        return reponse.content[0].text, passages


if __name__ == "__main__":
    assistant = Assistant()
    question = "Un étudiant peut-il garder sa bourse pendant l'été ?"
    texte, passages = assistant.repondre(question)
    print(texte)

    print("\nSources :")
    for chunk, score in passages:
        print(" -", chunk["source"], "chunk", chunk["numero"], "| score", score)