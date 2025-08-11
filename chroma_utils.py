import chromadb
from chromadb.utils.embedding_functions import SentenceTransformerEmbeddingFunction
from app import read_document, split_text
import os

client = chromadb.PersistentClient(path="chroma_db")

sentence_transformer_ef = SentenceTransformerEmbeddingFunction("all-MiniLM-L6-v2")

collection = client.get_or_create_collection(name="document_collection", embedding_function= sentence_transformer_ef)


def process_document(file_path: str):
    try:
        # Read the docs:
        content = read_document(file_path)

        # split into chunks
        chunks = split_text(content)

        # prepare metadata
        file_name = os.path.basename(file_path)
        metadatas = [{'source': file_name, "chunk": i} for i in range(len(chunks))]
        ids = [f"{file_name}_chunk_{i}" for i in range(len(chunks))]
        return ids, chunks, metadatas
    
    except Exception as e:
        print(f"Error processing {file_path}: {str(e)}")
        return [], [], []
    
def add_to_collection(collection, ids, texts, metadatas):
    #Add document to collection in batches
    if not texts:
        return
    batch_size = 100

    for i in range(0, len(texts), batch_size):
        end_idx = min( i + batch_size, len(texts))
        collection.add(
            documents=texts[i:end_idx],
            metadatas=metadatas[i:end_idx],
            ids=ids[i:end_idx]
        )

def process_and_add_documents(collections, folder_path: str):
    files = [os.path.join(folder_path, file)
             for file in os.listdir(folder_path)
             if os.path.isfile(os.path.join(folder_path, file))
             ]
    
    for file_path in files:
        print(f"Processing {os.path.basename(file_path)}...")
        ids, texts, metadatas = process_document(file_path)
        add_to_collection(collection, ids, texts, metadatas)
        print(f"Added {len(texts)} chunks to collection")

    # Initialize chromadb collection

collection = client.get_or_create_collection(
    name="documents_collection",
    embedding_function=sentence_transformer_ef
)

# Process and add docs from folder
folder_path = "docs"
process_and_add_documents(collection, folder_path)


# Semantic search
def semantic_search(collection, query:str, n_results: int = 4):
    results = collection.query(
        query_texts = [query],
        n_results = n_results
    )

    return results

def get_context_with_sources(results):
    context = "\n\n".join(results['documents'][0])

    sources = [
        f"{meta['source']} (chunk {meta['chunk']})"
        for meta in results['metadatas'][0]
    ]
    return context, sources

    