from typing import Dict
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores import Chroma


def rag_agent(state: Dict):

    print("🔥 RAG retrieval started")

    embeddings = HuggingFaceEmbeddings(
        model_name="sentence-transformers/all-MiniLM-L6-v2"
    )

    vectorstore = Chroma(
        persist_directory="./chroma_db",
        embedding_function=embeddings
    )

    retriever = vectorstore.as_retriever(search_kwargs={"k": 5})

    docs = retriever.invoke(
        "full resume including name email phone skills projects education experience certifications achievements"
    )

    full_resume_text = "\n".join([d.page_content for d in docs])

    print("\n========== RAG RETRIEVED ==========")
    print(full_resume_text[:800])
    print("===================================")

    state["resume_context"] = full_resume_text

    return state
