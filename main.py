from dotenv import load_dotenv
from pathlib import Path
import groq
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_qdrant import QdrantVectorStore
from langchain_huggingface import HuggingFaceEmbeddings 

# Read the PDF
file = Path(__file__).parent/"askrag.pdf"
loader = PyPDFLoader(file_path=str(file))
doc = loader.load()
print(doc[0].page_content)

# Convert it into chunks
chunks = RecursiveCharacterTextSplitter(
    chunk_size = 1000,
    chunk_overlap = 500
).split_documents(doc)

print(f"Size of Chunks {len(chunks)}")

# Chunks to Embeddings

hf_embeddings = HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")


# Store to Vectore DB -> Qdrant

vectordb = QdrantVectorStore.from_documents(
    documents = chunks,
    embedding = hf_embeddings,
    url = "http://localhost:6333/",
    collection_name = "Hexa_RAG"
)
print("Successfully! Uploaded the chunks ✅")