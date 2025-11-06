# backend/core/query.py
from typing import Optional
from agents.rag_agent import create_rag_agent
from utils.tool_loader import load_tools

def query_rag(user_query: str, vectorstore, llm, top_k: int = 5) -> str:
    """
    Run retrieval + generation sequence using RAG agent.
    """
    rag = create_rag_agent(vectorstore, llm, top_k=top_k)
    # Many LangChain runnables accept a dict or string depending on method
    try:
        output = rag.run(user_query)
    except Exception:
        # fallback: do manual retrieval + llm call
        retriever = vectorstore.as_retriever(search_kwargs={"k": top_k})
        docs = retriever.get_relevant_documents(user_query)
        context = "\n\n".join([d.page_content for d in docs])
        prompt = f"Use the context below to answer the question.\n\nContext:\n{context}\n\nQuestion: {user_query}"
        output = llm.call_as_llm(prompt) if hasattr(llm, "call_as_llm") else llm(prompt)
    return output

def retrieve_only(query: str, vectorstore, top_k: int = 5):
    retriever = vectorstore.as_retriever(search_kwargs={"k": top_k})
    docs = retriever.get_relevant_documents(query)
    return docs
