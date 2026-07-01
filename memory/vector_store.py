"""Long-term vector memory using ChromaDB."""

import logging
import uuid
from typing import Any, Dict, List, Optional

import chromadb
from chromadb.config import Settings
from sentence_transformers import SentenceTransformer

import config

logger = logging.getLogger("vector_memory")


class VectorMemory:
    """Persistent vector memory using ChromaDB for RAG-style retrieval."""

    def __init__(self, persist_dir: Optional[str] = None) -> None:
        self.persist_dir = persist_dir or config.CHROMA_PERSIST_DIR
        self.embedding_model = config.EMBEDDING_MODEL
        self._embedder: Optional[SentenceTransformer] = None
        self._client: Optional[chromadb.Client] = None
        self._collection: Optional[chromadb.Collection] = None
        self._init_store()

    def _init_store(self) -> None:
        try:
            self._client = chromadb.PersistentClient(
                path=self.persist_dir,
                settings=Settings(anonymized_telemetry=False)
            )
            self._collection = self._client.get_or_create_collection("memories")
            self._embedder = SentenceTransformer(self.embedding_model)
            logger.info(f"Vector memory initialized at {self.persist_dir}")
        except Exception as e:
            logger.error(f"Failed to init vector store: {e}")
            raise

    def add(self, text: str, metadata: Optional[Dict[str, Any]] = None) -> None:
        """Add a fact/memory to long-term storage."""
        if not text or not text.strip():
            return
        try:
            embedding = self._embedder.encode(text).tolist()
            doc_id = str(uuid.uuid4())
            self._collection.add(
                ids=[doc_id],
                embeddings=[embedding],
                documents=[text],
                metadatas=[metadata or {}]
            )
            logger.debug(f"Added memory: {text[:50]}...")
        except Exception as e:
            logger.error(f"Failed to add memory: {e}")
            raise

    def query(self, query_text: str, n_results: int = 5) -> List[str]:
        """Search memories similar to query."""
        try:
            embedding = self._embedder.encode(query_text).tolist()
            results = self._collection.query(
                query_embeddings=[embedding],
                n_results=n_results
            )
            documents = results.get("documents", [[]])[0]
            return [str(doc) for doc in documents if doc]
        except Exception as e:
            logger.error(f"Query failed: {e}")
            return []

    def count(self) -> int:
        """Return number of stored memories."""
        try:
            return self._collection.count()
        except Exception:
            return 0

    def clear(self) -> None:
        """Delete all memories."""
        try:
            self._client.delete_collection("memories")
            self._collection = self._client.get_or_create_collection("memories")
            logger.info("Vector memory cleared.")
        except Exception as e:
            logger.error(f"Failed to clear memory: {e}")

    def close(self) -> None:
        """Cleanup resources."""
        logger.info("Vector memory closed.")
