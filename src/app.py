import streamlit as st
from rag import Assistant

st.set_page_config(page_title="Assistant aides étudiantes", page_icon="🎓")
st.title("🎓 Assistant aides étudiantes")
st.write(
    "Pose une question sur les bourses et aides étudiantes. "
    "L'assistant répond uniquement à partir de pages de service-public.fr "
    "(copiées le 3 décembre 2026) et cite ses sources."
)


@st.cache_resource
def charger():
    return Assistant()


assistant = charger()

question = st.text_input("Ta question")

if question:
    with st.spinner("Recherche en cours..."):
        texte, passages = assistant.repondre(question)
    st.markdown(texte)
    with st.expander("Passages utilisés"):
        for chunk, score in passages:
            st.caption(f"{chunk['source']} — chunk {chunk['numero']} — score {score}")
            st.text(chunk["texte"])

st.caption(
    "Limites : petit corpus (4 pages), montants valables à la date de copie, "
    "vérifie toujours sur service-public.fr."
)