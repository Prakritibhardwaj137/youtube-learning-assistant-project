"""
FAISS vector database manager for YouLearn AI.
Handles indexing and retrieval of embeddings.
"""

from typing import Optional
import numpy as np
import faiss
from pathlib import Path
from sentence_transformers import SentenceTransformer
from utils.logger import logger
import config


class FAISSManager:
    """Manager for FAISS vector index."""

    def __init__(self, embedding_model: str = config.EMBEDDING_MODEL):
        """
        Initialize FAISS manager.

        Args:
            embedding_model: HuggingFace model name for embeddings
        """
        try:
            self.model = SentenceTransformer(embedding_model)
            self.embedding_dim = self.model.get_sentence_embedding_dimension()
            self.index: Optional[faiss.IndexFlatL2] = None
            self.chunks: list[str] = []
            logger.info(f"Initialized FAISS manager with model: {embedding_model}")
        except Exception as e:
            logger.error(f"Error initializing FAISS manager: {e}")
            raise

    def create_index(self, chunks: list[str]) -> bool:
        """
        Create FAISS index from text chunks.

        Args:
            chunks: List of text chunks

        Returns:
            True if successful, False otherwise
        """
        try:
            if not chunks:
                logger.warning("No chunks provided for indexing")
                return False

            self.chunks = chunks
            embeddings = self.model.encode(chunks, show_progress_bar=True)
            embeddings = np.array(embeddings).astype('float32')

            self.index = faiss.IndexFlatL2(self.embedding_dim)
            self.index.add(embeddings)

            logger.info(f"Created FAISS index with {len(chunks)} chunks")
            return True

        except Exception as e:
            logger.error(f"Error creating FAISS index: {e}")
            return False

    def search(self, query: str, top_k: int = 5) -> list[tuple[str, float]]:
        """
        Search for similar chunks using query text.

        Args:
            query: Query text
            top_k: Number of results to return

        Returns:
            List of (chunk_text, score) tuples
        """
        try:
            if not self.index or not self.chunks:
                logger.warning("Index not initialized")
                return []

            query_embedding = self.model.encode([query])[0]
            query_embedding = np.array([query_embedding]).astype('float32')

            distances, indices = self.index.search(query_embedding, top_k)

            results = []
            for idx, distance in zip(indices[0], distances[0]):
                if idx < len(self.chunks):
                    results.append((self.chunks[idx], float(distance)))

            logger.info(f"Found {len(results)} results for query")
            return results

        except Exception as e:
            logger.error(f"Error searching index: {e}")
            return []

    def save_index(self, filepath: Path) -> bool:
        """
        Save FAISS index to disk.

        Args:
            filepath: Path to save index

        Returns:
            True if successful, False otherwise
        """
        try:
            if not self.index:
                logger.warning("No index to save")
                return False

            filepath.parent.mkdir(parents=True, exist_ok=True)
            faiss.write_index(self.index, str(filepath))

            chunks_file = filepath.with_suffix('.txt')
            with open(chunks_file, 'w', encoding='utf-8') as f:
                for chunk in self.chunks:
                    f.write(chunk + '\n<|CHUNK_SEP|>\n')

            logger.info(f"Saved FAISS index to {filepath}")
            return True

        except Exception as e:
            logger.error(f"Error saving FAISS index: {e}")
            return False

    def load_index(self, filepath: Path) -> bool:
        """
        Load FAISS index from disk.

        Args:
            filepath: Path to load index from

        Returns:
            True if successful, False otherwise
        """
        try:
            if not filepath.exists():
                logger.warning(f"Index file not found: {filepath}")
                return False

            self.index = faiss.read_index(str(filepath))

            chunks_file = filepath.with_suffix('.txt')
            if chunks_file.exists():
                with open(chunks_file, 'r', encoding='utf-8') as f:
                    content = f.read()
                    self.chunks = [c.strip() for c in content.split('<|CHUNK_SEP|>') if c.strip()]

            logger.info(f"Loaded FAISS index from {filepath}")
            return True

        except Exception as e:
            logger.error(f"Error loading FAISS index: {e}")
            return False

    def clear(self) -> None:
        """Clear the index and chunks."""
        self.index = None
        self.chunks = []
        logger.info("Cleared FAISS index")
