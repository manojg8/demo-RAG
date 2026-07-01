import os
from dotenv import load_dotenv
from src.vectorstore import FaissVectorStore
from langchain_groq import ChatGroq

load_dotenv()  # Load environment variables from .env file

class RagSearch:
    def __init__(self, persist_dir: str = "faiss_store", embedding_model: str = "all-MiniLM-L6-v2", llm_model: str = "llama-3.1-8b-instant"):
        self.vectorstore = FaissVectorStore(persist_dir, embedding_model)
        #load or build vectorstore
        faiss_path = os.path.join(persist_dir, "faiss.index")
        meta_path = os.path.join(persist_dir, "metadata.pkl")
        if not (os.path.exists(faiss_path) and os.path.exists(meta_path)):
            from src.data_loader import load_all_documents
            docs = load_all_documents("data")
            self.vectorstore.build_from_documents(docs)
        else:
            self.vectorstore.load()
        
        self.llm_model = llm_model
        groq_api_key = os.getenv("GROQ_API_KEY")
        self.llm = ChatGroq(groq_api_key=groq_api_key, model_name=self.llm_model)
        print(f"[INFO] GROQ LLM Initiated: {self.llm_model}")

    def update_model(self, llm_model: str):
        if self.llm_model != llm_model:
            self.llm_model = llm_model
            groq_api_key = os.getenv("GROQ_API_KEY")
            self.llm = ChatGroq(groq_api_key=groq_api_key, model_name=self.llm_model)
            print(f"[INFO] GROQ LLM Updated to: {self.llm_model}")

    def search_and_summarize(self, query:str, top_k: int = 5):
        summary, _ = self.search_with_sources(query, top_k=top_k)
        return summary

    def search_with_sources(self, query: str, top_k: int = 5):
        results = self.vectorstore.query(query, top_k=top_k)
        texts = [r["metadata"].get("text", "") for r in results if r["metadata"]]
        context = "\n\n".join(texts)
        if not context:
            return "no relevant document found", []
        prompt = f"""Summerize the following contect for the query: '{query}'\n\nContext:\n{context}\n\nSummary:"""
        response = self.llm.invoke([prompt])
        return response.content, results

#example usage
if __name__ == "__main__":
    rag_search = RagSearch()
    query = "what is attention machanism?"
    summary, sources = rag_search.search_with_sources(query, top_k=3)
    print("Summary:", summary)
    print("Sources:", len(sources))

