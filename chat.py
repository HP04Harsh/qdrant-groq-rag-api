from dotenv import load_dotenv
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_qdrant import QdrantVectorStore
import os
import groq

load_dotenv()
client = groq.Client(api_key=os.getenv('GROQ_API'))

# Call Embedding Model
embeddings = HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")

# Load Data from Vector Store
vector_db = QdrantVectorStore.from_existing_collection(
    url = "http://localhost:6333/",
    collection_name = "Hexa_RAG",
    embedding = embeddings
)


# 3. Continuous Loop
while True:
    # Ask User for Questions
    user_query = input("Ask something: ")
    
    # Exit condition
    if user_query.lower() in ["exit", "quit", "q"]:
        print("🤖 Goodbye! Have a great day.")
        break
        
    if not user_query.strip():
        continue

    # Search from Qdrant based on current query
    search_results = vector_db.similarity_search(query=user_query)

    # Relevant chunks to add in prompt
    context = "\n\n".join(
        f"Page Content: {r.page_content}\n"
        f"Page_Number: {r.metadata.get('page_labels')}\n"
        f"File Location: {r.metadata.get('source')}"
        for r in search_results
    )

    # System Prompt with Context
    SYSTEM_PROMPT = f"""
You are a helpful AI assistant who answers user queries based on the
available context retrieved from a PDF file along with page content and page number.
You should only answer based on the following context and navigate the
user to open the right page number to know more.

Context:
{context}
"""
    
    try:
        response = client.chat.completions.create(
            model="openai/gpt-oss-120b",
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": user_query}
            ]
        )

        print("\n🤖", response.choices[0].message.content)
        print("-" * 50)
        
    except Exception as e:
        print(f"❌ Error: {e}")