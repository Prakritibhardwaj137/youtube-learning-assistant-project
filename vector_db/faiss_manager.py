"""
FAISS vector database manager for YouLearn AI.
Uses LangChain FAISS VectorStore with HuggingFaceEmbeddings
for embedding generation and similarity search.
"""

from typing import Optional
from pathlib import Path
from langchain_community.vectorstores import FAISS
from langchain_huggingface import HuggingFaceEmbeddings
from utils.logger import logger
import config


class FAISSManager:
    """Manager for FAISS vector index using LangChain."""

    def __init__(self, embedding_model: str = config.EMBEDDING_MODEL):
        """
        Initialize FAISS manager.

        Args:
            embedding_model: HuggingFace model name for embeddings
        """
        try:
            self.embeddings = HuggingFaceEmbeddings(model_name=embedding_model)
            self.vector_store: Optional[FAISS] = None
            self.chunks: list[str] = []
            logger.info(f"Initialized FAISS manager with model: {embedding_model}")
        except Exception as e:
            logger.error(f"Error initializing FAISS manager: {e}")
            raise

    def create_index(self, chunks: list[str]) -> bool:
        """
        Create FAISS index from text chunks using LangChain.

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
            # LangChain FAISS.from_texts handles both embedding and indexing
            self.vector_store = FAISS.from_texts(chunks, self.embeddings)

            logger.info(f"Created FAISS index with {len(chunks)} chunks")
            return True

        except Exception as e:
            logger.error(f"Error creating FAISS index: {e}")
            return False

    def search(self, query: str, top_k: int = 5) -> list[tuple[str, float]]:
        """
        Search for similar chunks using query text.

        Uses LangChain's similarity_search_with_score which returns
        (Document, distance) pairs. Distance is L2 — lower is more similar.

        Args:
            query: Query text
            top_k: Number of results to return

        Returns:
            List of (chunk_text, score) tuples
        """
        try:
            if not self.vector_store:
                logger.warning("Index not initialized")
                return []

            # similarity_search_with_score returns list of (Document, float)
            results = self.vector_store.similarity_search_with_score(query, k=top_k)

            formatted = []
            for doc, score in results:
                formatted.append((doc.page_content, float(score)))

            logger.info(f"Found {len(formatted)} results for query")
            return formatted

        except Exception as e:
            logger.error(f"Error searching index: {e}")
            return []

    def get_retriever(self, top_k: int = 5):
        """
        Get a LangChain retriever object for use in LCEL chains.

        Args:
            top_k: Number of results per query

        Returns:
            LangChain BaseRetriever or None if index is not built
        """
        if not self.vector_store:
            logger.warning("Index not initialized, cannot create retriever")
            return None

        return self.vector_store.as_retriever(search_kwargs={"k": top_k})

    def save_index(self, filepath: Path) -> bool:
        """
        Save FAISS index to disk using LangChain's save_local.

        Saves as a directory with index.faiss and index.pkl inside.
        Also saves chunks.txt alongside for metadata.

        Args:
            filepath: Base path (e.g. vector_db/video_id_index.faiss)
                      The .faiss extension is stripped and a directory is created.

        Returns:
            True if successful, False otherwise
        """
        try:
            if not self.vector_store:
                logger.warning("No index to save")
                return False

            # Use a directory for LangChain FAISS save_local
            save_dir = filepath.with_suffix('')
            save_dir.mkdir(parents=True, exist_ok=True)

            self.vector_store.save_local(str(save_dir))

            # Also save chunks for metadata (backward-compatible)
            chunks_file = filepath.with_suffix('.txt')
            with open(chunks_file, 'w', encoding='utf-8') as f:
                for chunk in self.chunks:
                    f.write(chunk + '\n<|CHUNK_SEP|>\n')

            logger.info(f"Saved FAISS index to {save_dir}")
            return True

        except Exception as e:
            logger.error(f"Error saving FAISS index: {e}")
            return False

    def load_index(self, filepath: Path) -> bool:
        """
        Load FAISS index from disk using LangChain's load_local.

        Args:
            filepath: Base path (e.g. vector_db/video_id_index.faiss)
                      Expects a directory named video_id_index containing
                      index.faiss and index.pkl.

        Returns:
            True if successful, False otherwise
        """
        try:
            load_dir = filepath.with_suffix('')
            index_file = load_dir / "index.faiss"

            if not index_file.exists():
                logger.warning(f"Index file not found: {index_file}")
                return False

            self.vector_store = FAISS.load_local(
                str(load_dir),
                self.embeddings,
                allow_dangerous_deserialization=True,
            )

            # Load chunks metadata
            chunks_file = filepath.with_suffix('.txt')
            if chunks_file.exists():
                with open(chunks_file, 'r', encoding='utf-8') as f:
                    content = f.read()
                    self.chunks = [c.strip() for c in content.split('<|CHUNK_SEP|>') if c.strip()]

            logger.info(f"Loaded FAISS index from {load_dir}")
            return True

        except Exception as e:
            logger.error(f"Error loading FAISS index: {e}")
            return False

    def clear(self) -> None:
        """Clear the index and chunks."""
        self.vector_store = None
        self.chunks = []
        logger.info("Cleared FAISS index")
