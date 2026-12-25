import os 
import hashlib
import json
from pathlib import Path
from dotenv import load_dotenv
import pandas as pd
import pypdf


from langchain_community.document_loaders import PyPDFLoader, TextLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_ollama import OllamaEmbeddings
from langchain_community.vectorstores import FAISS
# from langchain.schema import Document



#########################
##load environment variables from .env file
#########################
script_dir = Path(__file__).parent #points to experiment/phase-0
project_dir = script_dir.parent #climbs up 1 level to project root directory
load_dotenv(dotenv_path=project_dir / '.env') #load environment variables from .env file




DOCUMENT_PATH = os.getenv('SOP_DOCUMENT_PATH', project_dir / 'data' / 'SOP.pdf') #points to SOP.pdf file in data folder
INDEX_PATH = os.getenv('INDEX_PATH', 'output/faiss_index') #points to faiss_index folder in output folder
cache_dir = project_dir / 'cache' #points to cache folder in project root directory
cache_dir.mkdir(parents=True, exist_ok=True) #create cache folder if it doesn't exist
HASH_CACHE_FILE = cache_dir / 'ingestion_hash_cache.json' #points to hash_cache.json file in cache folder
#points to SOP.pdf file in data folder
hash_cache = {}
if HASH_CACHE_FILE.exists():
    try:
        with open(HASH_CACHE_FILE, 'r') as f:
                hash_cache = json.load(f)
    except json.JSONDecodeError:
        hash_cache = {}
        print("Error: Invalid JSON in hash cache file.")


def ingest_sop():

    # 1. Load SOP
    print("Loading SOP document...")
    if not Path(DOCUMENT_PATH).exists():
        raise FileNotFoundError(DOCUMENT_PATH)

    loader = TextLoader(DOCUMENT_PATH)
    documents = loader.load()


    

    print(f"Pages loaded: {len(documents)}")

    # 2. Split into chunks
    print("Splitting document into chunks...")

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=200,
        separators=["\n\n", "\n", ". ", " ", ""]
    )

    chunks = splitter.split_documents(documents)

    print(f"Total chunks created: {len(chunks)}")

    # 3. Initialize Ollama embeddings
    print("Initializing embedding model...")

    embeddings = OllamaEmbeddings(
        model=os.environ.get('EMBEDDINGS_MODEL', 'llama2-7b'),
        base_url="http://localhost:11434"
    )

    # 4. Generate embeddings and create FAISS index
    print("Generating embeddings and creating FAISS index...")

    vectorstore = FAISS.from_documents(
        documents=chunks,
        embedding=embeddings
    )

    # 5. Save index locally
    vectorstore.save_local(INDEX_PATH)

    print(f"FAISS index saved to: {INDEX_PATH}")
    print(f"Total indexed chunks: {vectorstore.index.ntotal}")

    return vectorstore


if __name__ == "__main__":
    ingest_sop()
