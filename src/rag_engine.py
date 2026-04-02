import os
import re
from typing import List, Dict

# Langchain text splitting
from langchain_text_splitters import MarkdownHeaderTextSplitter

# ChromaDB for Vector Storage
import chromadb
from chromadb.utils import embedding_functions

# Sentence Transformers for embeddings & Cross-Encoder for Re-ranking
from sentence_transformers import CrossEncoder

class AdvancedRAGEngine:
    def __init__(self, db_path="./chroma_db", collection_name="telecom_manuals"):
        self.db_path = db_path
        self.collection_name = collection_name
        
        # 1. Initialize ChromaDB client (Persists to disk)
        self.chroma_client = chromadb.PersistentClient(path=self.db_path)
        
        # 2. Use a fast, local embedding model (Sentence Transformers)
        # all-MiniLM-L6-v2 is widely used for semantic search (384 dimensions)
        self.embedding_func = embedding_functions.SentenceTransformerEmbeddingFunction(
            model_name="all-MiniLM-L6-v2"
        )
        
        # Get or create the collection
        self.collection = self.chroma_client.get_or_create_collection(
            name=self.collection_name,
            embedding_function=self.embedding_func
        )
        
        # 3. Initialize Cross-Encoder for advanced Re-Ranking
        print("[Initializing Cross-Encoder] Loading ms-marco-MiniLM-L-6-v2...")
        self.cross_encoder = CrossEncoder('cross-encoder/ms-marco-MiniLM-L-6-v2')

    def ingest_manuals(self, manuals_dir="manuals"):
        """Reads Markdown manuals, chunks them semantically, and stores them in ChromaDB."""
        
        if not os.path.exists(manuals_dir):
            print(f"Error: {manuals_dir} directory not found.")
            return

        print(f"\n[Ingesting] Reading manuals from ./{manuals_dir}...")
        
        headers_to_split_on = [
            ("#", "Header 1"),
            ("##", "Header 2"),
            ("###", "Header 3"),
        ]
        markdown_splitter = MarkdownHeaderTextSplitter(headers_to_split_on=headers_to_split_on)
        
        documents = []
        metadatas = []
        ids = []
        
        chunk_id = 0
        
        for filename in os.listdir(manuals_dir):
            if not filename.endswith(".md"):
                continue
                
            vendor = "Cisco" if "cisco" in filename.lower() else "Juniper" if "juniper" in filename.lower() else "Unknown"
            
            filepath = os.path.join(manuals_dir, filename)
            with open(filepath, 'r', encoding='utf-8') as f:
                markdown_document = f.read()
                
            # Split semantically by markdown headers
            md_header_splits = markdown_splitter.split_text(markdown_document)
            
            for split in md_header_splits:
                content = split.page_content
                meta = split.metadata
                
                # We skip introductory texts that don't have Troubleshooting steps
                if "Target Code:" in content or "Header 2" in meta:
                    # Extract the fault code if present in the text
                    fault_code = "UNKNOWN"
                    match = re.search(r'Target Code:\s*(`?[A-Z0-9-]+`?)', content)
                    if match:
                        fault_code = match.group(1).replace('`', '').strip()
                    
                    # Also try to associate the chunk with a preceding error category
                    if "Header 2" in meta and fault_code == "UNKNOWN":
                        # Attempt mapping by title logic
                        title = meta["Header 2"].lower()
                        if "hardware" in title: fault_code = "ERR-HW-OVL"
                        elif "signal" in title: fault_code = "ERR-5G-SIG"
                        elif "link" in title: fault_code = "ERR-LNK-FAIL"

                    meta["vendor"] = vendor
                    meta["fault_code"] = fault_code
                    
                    # Convert dict values to string required by chroma
                    clean_meta = {k: str(v) for k,v in meta.items()}
                    
                    # Build rich context string
                    h1 = meta.get("Header 1", vendor)
                    h2 = meta.get("Header 2", "")
                    h3 = meta.get("Header 3", "")
                    rich_content = f"[{h1}] {h2} - {h3}\n{content}"
                    
                    documents.append(rich_content)
                    metadatas.append(clean_meta)
                    ids.append(f"chunk_{chunk_id}")
                    chunk_id += 1

        if documents:
            # Clear existing data so we don't duplicate on re-runs
            if self.collection.count() > 0:
                print("Clearing old collection data...")
                # chroma doesn't have a simple drop_records, so we delete collection and recreate
                self.chroma_client.delete_collection(self.collection_name)
                self.collection = self.chroma_client.create_collection(
                    name=self.collection_name, 
                    embedding_function=self.embedding_func
                )

            print(f"Adding {len(documents)} semantic chunks to Vector DB...")
            self.collection.add(
                documents=documents,
                metadatas=metadatas,
                ids=ids
            )
            print("✅ Ingestion Complete.")
        else:
            print("No valid troubleshoot chunks found.")


    def get_troubleshooting_steps(self, fault_code: str, vendor=None) -> List[Dict]:
        """
        Advanced Two-Stage Retrieval:
        1. Fast vector similarity search in ChromaDB (Top K=10)
        2. Cross-Encoder re-ranking for highest accuracy (Top K=3)
        """
        
        query = f"How to resolve network error {fault_code} showing symptoms of link failure, signal degradation or hardware overload?"
        
        # Filter by vendor if specified
        where_clause = {}
        if vendor:
            where_clause["vendor"] = vendor
            
        # 1. First Stage Document Retrieval (ChromaDB Vector Match)
        results = self.collection.query(
            query_texts=[query],
            n_results=10, # Retrieve slightly more to re-rank
            where=where_clause if where_clause else None
        )
        
        if not results['documents'][0]:
            return []

        retrieved_docs = results['documents'][0]
        retrieved_metadatas = results['metadatas'][0]

        # 2. Second Stage Re-Ranking (Cross Encoder)
        # Create pairs of (Query, Document)
        cross_inp = [[query, doc] for doc in retrieved_docs]
        
        # Predict relevance scores
        scores = self.cross_encoder.predict(cross_inp)
        
        # Sort documents by their re-ranking score (descending)
        ranked_results = sorted(
            zip(scores, retrieved_docs, retrieved_metadatas), 
            key=lambda x: x[0], 
            reverse=True
        )
        
        # Return Top 3 best matches
        top_3 = ranked_results[:3]
        
        output = []
        for score, doc, meta in top_3:
            output.append({
                "score": float(score),
                "vendor": meta.get("vendor", "Unknown"),
                "header": meta.get("Header 2", ""),
                "content": doc
            })
            
        return output

if __name__ == "__main__":
    print("====================================")
    print("🚀 PROXIMA CENTAURI RAG ENGINE 5G")
    print("====================================\n")
    
    engine = AdvancedRAGEngine()
    
    # 1. Ingest
    engine.ingest_manuals()
    
    # 2. Test
    test_fault = "ERR-5G-SIG"
    test_vendor = "Cisco"
    
    print(f"\n🔍 Testing Retrieval for: '{test_fault}' on '{test_vendor}' Hardware...")
    results = engine.get_troubleshooting_steps(test_fault, vendor=test_vendor)
    
    if not results:
        print("No results found.")
    else:
        for i, res in enumerate(results, 1):
            print(f"\n--- [Rank {i}] Score: {res['score']:.2f} | {res['vendor']} ---")
            print(res['content'].strip())
