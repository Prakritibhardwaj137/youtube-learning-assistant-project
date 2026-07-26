"""
RAG (Retrieval-Augmented Generation) pipeline for YouLearn AI.
Handles transcript chunking, embedding, and retrieval.
"""

from typing import Optional
import re
from pathlib import Path
from vector_db.faiss_manager import FAISSManager
from services.gemini import get_gemini_service
from services.transcript import clean_transcript
from utils.logger import logger
import config


class RAGPipeline:
    """End-to-end RAG pipeline for transcript processing."""

    def __init__(self):
        """Initialize RAG pipeline."""
        self.faiss_manager = FAISSManager()
        self.gemini = get_gemini_service()
        self.transcript: Optional[str] = None
        self.chunks: list[str] = []
        self.video_id: Optional[str] = None
        logger.info("Initialized RAG Pipeline")

    def chunk_transcript(
        self,
        transcript: str,
        chunk_size: int = config.RAG_CHUNK_SIZE,
        chunk_overlap: int = config.RAG_CHUNK_OVERLAP,
    ) -> list[str]:
        """
        Split transcript into overlapping chunks.

        Args:
            transcript: Full transcript text
            chunk_size: Size of each chunk in characters
            chunk_overlap: Overlap between chunks in characters

        Returns:
            List of text chunks
        """
        try:
            cleaned = clean_transcript(transcript)
            chunks = []
            start = 0

            while start < len(cleaned):
                end = start + chunk_size
                chunk = cleaned[start:end]

                last_period = chunk.rfind('.')
                if last_period > 0 and end < len(cleaned):
                    end = start + last_period + 1

                chunks.append(cleaned[start:end].strip())
                start = end - chunk_overlap

            self.chunks = chunks
            logger.info(f"Created {len(chunks)} chunks from transcript")
            return chunks

        except Exception as e:
            logger.error(f"Error chunking transcript: {e}")
            return []

    def build_index(self, transcript: str, chunk_size: int = config.RAG_CHUNK_SIZE) -> bool:
        """
        Build FAISS index from transcript.

        Args:
            transcript: Full transcript text
            chunk_size: Size of each chunk

        Returns:
            True if successful, False otherwise
        """
        try:
            self.transcript = transcript
            chunks = self.chunk_transcript(transcript, chunk_size)

            if not chunks:
                logger.error("Failed to create chunks")
                return False

            success = self.faiss_manager.create_index(chunks)
            logger.info(f"Index built with {len(chunks)} chunks")
            return success

        except Exception as e:
            logger.error(f"Error building index: {e}")
            return False

    def retrieve(
        self,
        query: str,
        top_k: int = config.RAG_TOP_K,
    ) -> list[tuple[str, float]]:
        """
        Retrieve relevant chunks for a query.

        Args:
            query: User query
            top_k: Number of results to return

        Returns:
            List of (chunk_text, similarity_score) tuples
        """
        try:
            if not self.faiss_manager.index:
                logger.warning("Index not initialized")
                return []

            results = self.faiss_manager.search(query, top_k)
            logger.info(f"Retrieved {len(results)} chunks for query")
            return results

        except Exception as e:
            logger.error(f"Error retrieving chunks: {e}")
            return []

    def answer_question(
        self,
        query: str,
        top_k: int = config.RAG_TOP_K,
        temperature: float = config.DEFAULT_TEMPERATURE,
    ) -> tuple[Optional[str], list[str]]:
        """
        Answer a question using RAG.

        Args:
            query: User question
            top_k: Number of chunks to retrieve
            temperature: LLM temperature

        Returns:
            Tuple of (answer, source_chunks)
        """
        try:
            retrieved = self.retrieve(query, top_k)

            if not retrieved:
                return "I couldn't find this information inside the uploaded video.", []

            source_chunks = [chunk for chunk, _ in retrieved]
            context = "\n\n".join(source_chunks)

            prompt = f"""Based on the following transcript context, answer the user's question.

CONTEXT:
{context}

QUESTION: {query}

Please provide a clear and helpful answer based only on the provided context."""

            answer = self.gemini.generate_response(
                prompt=prompt,
                system_prompt=config.RAG_SYSTEM_PROMPT,
                temperature=temperature,
                max_tokens=1000,
            )

            return answer, source_chunks

        except Exception as e:
            logger.error(f"Error answering question: {e}")
            return f"Error processing query: {str(e)}", []

    def save_index(self, video_id: str) -> bool:
        """
        Save index to disk.

        Args:
            video_id: YouTube video ID

        Returns:
            True if successful, False otherwise
        """
        try:
            filepath = config.VECTOR_DB_DIR / f"{video_id}_index.faiss"
            success = self.faiss_manager.save_index(filepath)
            if success:
                self.video_id = video_id
            return success
        except Exception as e:
            logger.error(f"Error saving index: {e}")
            return False

    def load_index(self, video_id: str) -> bool:
        """
        Load index from disk.

        Args:
            video_id: YouTube video ID

        Returns:
            True if successful, False otherwise
        """
        try:
            filepath = config.VECTOR_DB_DIR / f"{video_id}_index.faiss"
            success = self.faiss_manager.load_index(filepath)
            if success:
                self.video_id = video_id
            return success
        except Exception as e:
            logger.error(f"Error loading index: {e}")
            return False

    def clear(self) -> None:
        """Clear the pipeline."""
        self.faiss_manager.clear()
        self.transcript = None
        self.chunks = []
        self.video_id = None
        logger.info("Cleared RAG Pipeline")


def get_rag_pipeline() -> RAGPipeline:
    """Get or create RAG pipeline instance."""
    if not hasattr(get_rag_pipeline, "_instance"):
        get_rag_pipeline._instance = RAGPipeline()
    return get_rag_pipeline._instance
