from dotenv import load_dotenv
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_qdrant import QdrantVectorStore
import os
import groq


load_dotenv()
client = groq.Client(api_key=os.getenv('GROQ_API'))

# Call Embedding Model
embeddings = HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")

vectordb = QdrantVectorStore.from_existing_collection(
    url = "http://localhost:6333/",
    collection_name = "rag_collection",
    embedding = embeddings
)

def process_query(query:str)->str:
    """
    Ye function hum seedha NAHI chalayenge.
    Queue ke through 'rq worker' isko background me chalayega.

    """
    print(f"Searching chunks for: {query}")
    search_results = vectordb.similarity_search(query=query)
    context = "\n\n".join(
        f"Page Content: {r.page_content}\n"
        f"Page Number: {r.metadata.get('page_label')}"
        for r in search_results
    )

    SYSTEM_PROMPT = f"""You are a helpful AI assistant. Sirf diye gaye
    context se jawab do aur page number batao.\n\nContext:\n{context}"""

    response = client.chat.completions.create(
        model = "qwen/qwen3.8-27b",
        messages = [
            {"role":"system", "content": SYSTEM_PROMPT},
            {"role":"user", "content":query}
        ]
    )
    return response.choices[0].message.content