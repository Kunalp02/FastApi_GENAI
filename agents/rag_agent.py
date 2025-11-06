# backend/agents/rag_agent.py

from typing import List

def create_rag_agent(vectorstore, llm, top_k: int = 5):
    """
    Modern RAG Agent for LangChain v0.3+
    - Uses retriever.invoke() instead of deprecated get_relevant_documents()
    - Compatible with any LCEL Runnable LLM (ChatOllama, OpenAI, etc.)
    """

    class RagAgent:
        def __init__(self, vs, llm_, k):
            self.vs = vs
            self.llm = llm_
            self.k = k

        def _retrieve(self, query: str) -> List[str]:
            """Retrieve relevant docs using the modern LCEL retriever API."""
            retriever = self.vs.as_retriever(search_kwargs={"k": self.k})
            docs = retriever.invoke(query)  # ✅ Modern API
            return docs

        def run(self, query: str) -> str:
            """Synchronous RAG flow."""
            try:
                docs = self._retrieve(query)
                if not docs:
                    return "No relevant information found in the database."

                context = "\n\n".join([d.page_content for d in docs])
                prompt = (
                    f"Use the context below to answer the question. "
                    f"If the answer isn't in the context, say 'I don't know.'\n\n"
                    f"Context:\n{context}\n\nQuestion: {query}"
                )

                # Support for different LLM call styles
                if hasattr(self.llm, "invoke"):
                    response = self.llm.invoke(prompt)
                elif hasattr(self.llm, "call_as_llm"):
                    response = self.llm.call_as_llm(prompt)
                else:
                    response = self.llm(prompt)

                # Handle LCEL-style output
                if isinstance(response, dict) and "output" in response:
                    return response["output"]

                return str(response)

            except Exception as e:
                return f"Error during RAG processing: {str(e)}"

    return RagAgent(vectorstore, llm, top_k)
