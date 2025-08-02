import pandas as pd
import chromadb
import uuid
from chromadb.utils.embedding_functions import SentenceTransformerEmbeddingFunction
from app.utils import setup_logger

logger = setup_logger("PortfolioDB")

class PortfolioDB:
    def __init__(self, file_path="my_portfolio.csv", persist_path="vectorstore"):
        logger.info("Initializing PortfolioDB")
        self.file_path = file_path
        self.embedding_function = SentenceTransformerEmbeddingFunction(model_name="all-MiniLM-L6-v2")
        self.chroma_client = chromadb.PersistentClient(path=persist_path)
        self.collection = self.chroma_client.get_or_create_collection(
            name="portfolio", embedding_function=self.embedding_function
        )
        try:
            self.data = pd.read_csv(self.file_path)
            logger.info(f"Loaded portfolio CSV: {self.file_path}")
        except Exception as e:
            logger.error("Failed to load CSV", exc_info=True)
            raise

    def load_data_to_chroma(self):
        logger.info("Loading portfolio data into ChromaDB")
        if self.collection.count() == 0:
            for _, row in self.data.iterrows():
                self.collection.add(
                    documents=[row["Techstack"]],
                    metadatas=[{"url": row["Links"]}],
                    ids=[str(uuid.uuid4())]
                )
            logger.info("Data successfully loaded into ChromaDB")
        else:
            logger.info("ChromaDB already contains data. Skipping load.")

    def query_links(self, query_text: str, top_k: int = 3):
        logger.info(f"Querying ChromaDB for: {query_text}")
        results = self.collection.query(query_texts=[query_text], n_results=top_k)
        links = [meta["url"] for meta in results.get("metadatas", [[]])[0] if "url" in meta]
        logger.info(f"Retrieved {len(links)} portfolio links")
        return links
