import os
import chromadb
from chromadb.config import Settings

os.environ["ANONYMIZED_TELEMETRY"] = "False"
os.environ["CHROMA_OTEL_SDK_ENABLED"] = "False"

# Suppress posthog telemetry errors
try:
    import posthog
    posthog.capture = lambda *args, **kwargs: None
except ImportError:
    pass


class ChromaSemanticCache:
    def __init__(self):
        self.client = chromadb.PersistentClient(
            path="./chroma_db",
            settings=Settings(anonymized_telemetry=False)
        )

        self.collection = self.client.get_or_create_collection(
            name="semantic_query_cache"
        )

    def add(
        self,
        query_id: str,
        embedding,
        response: str,
        metadata: dict = None
    ):
        self.collection.add(
            ids=[query_id],
            embeddings=[embedding],
            documents=[response],
            metadatas=[metadata or {}]
        )

    def search(self, embedding, top_k=1):
        results = self.collection.query(
            query_embeddings=[embedding],
            n_results=top_k
        )

        return results