"""
RAG (Retrieval-Augmented Generation) pipeline for YouLearn AI.
Uses LangChain components internally:
  - RecursiveCharacterTextSplitter for chunking
  - ChatPromptTemplate for prompt management
  - LCEL (RunnablePassthrough + StrOutputParser) for the answer chain
  - Retriever for similarity search
  - ChatGoogleGenerativeAI / ChatOpenAI wrappers for LLM calls

Preserves the existing public interface and fallback system (Gemini → Together AI → OpenAI).
"""

from typing import Optional
from operator import itemgetter
from pathlib import Path
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnablePassthrough, RunnableLambda
from langchain_core.output_parsers import StrOutputParser
from vector_db.faiss_manager import FAISSManager
from services.gemini import get_gemini_service, get_langchain_chat_model
from services.transcript import clean_transcript
from utils.logger import logger
import config


# Default RAG prompt template using LangChain's ChatPromptTemplate.
# This replaces the manual f-string prompt.
RAG_PROMPT = ChatPromptTemplate.from_messages([
    (
        "system",
        config.RAG_SYSTEM_PROMPT,
    ),
    (
        "human",
        "CONTEXT:\n{context}\n\nQUESTION: {question}\n\n"
        "Please provide a clear and helpful answer based only on the provided context.",
    ),
])


def format_docs(docs):
    """Join retrieved documents into a single context string."""
    return "\n\n".join(doc.page_content for doc in docs)


class RAGPipeline:
    """End-to-end RAG pipeline for transcript processing."""

    def __init__(self):
        """Initialize RAG pipeline with LangChain components."""
        self.faiss_manager = FAISSManager()
        self.gemini = get_gemini_service()
        self.transcript: Optional[str] = None
        self.chunks: list[str] = []
        self.video_id: Optional[str] = None
        # LCEL chain — built lazily when index is ready
        self._chain = None
        self._retriever = None
        logger.info("Initialized RAG Pipeline (LangChain-powered)")

    def _build_text_splitter(self):
        """Build a RecursiveCharacterTextSplitter from config."""
        return RecursiveCharacterTextSplitter(
            chunk_size=config.RAG_CHUNK_SIZE,
            chunk_overlap=config.RAG_CHUNK_OVERLAP,
            length_function=len,
            separators=["\n\n", "\n", ".", "!", "?", " ", ""],
        )

    def chunk_transcript(
        self,
        transcript: str,
        chunk_size: int = config.RAG_CHUNK_SIZE,
        chunk_overlap: int = config.RAG_CHUNK_OVERLAP,
    ) -> list[str]:
        """
        Split transcript into overlapping chunks using LangChain's
        RecursiveCharacterTextSplitter (replaces manual chunking).

        Args:
            transcript: Full transcript text
            chunk_size: Size of each chunk in characters
            chunk_overlap: Overlap between chunks in characters

        Returns:
            List of text chunks
        """
        try:
            cleaned = clean_transcript(transcript)

            splitter = RecursiveCharacterTextSplitter(
                chunk_size=chunk_size,
                chunk_overlap=chunk_overlap,
                length_function=len,
                separators=["\n\n", "\n", ".", "!", "?", " ", ""],
            )

            chunks = splitter.split_text(cleaned)
            self.chunks = chunks
            logger.info(f"Created {len(chunks)} chunks from transcript")
            return chunks

        except Exception as e:
            logger.error(f"Error chunking transcript: {e}")
            return []

    def build_index(self, transcript: str, chunk_size: int = config.RAG_CHUNK_SIZE) -> bool:
        """
        Build FAISS index from transcript.

        After index creation, builds the LCEL chain for answer_question.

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
            if success:
                # Build the LCEL chain now that the index is ready
                self._build_lcel_chain()

            logger.info(f"Index built with {len(chunks)} chunks")
            return success

        except Exception as e:
            logger.error(f"Error building index: {e}")
            return False

    def _build_lcel_chain(self):
        """
        Build the LangChain LCEL chain for question answering.

        Chain: query → retriever → format_docs → prompt → LLM → StrOutputParser
        """
        self._retriever = self.faiss_manager.get_retriever(top_k=config.RAG_TOP_K)
        if self._retriever is None:
            logger.error("Cannot build LCEL chain: retriever is None")
            self._chain = None
            return

        # Use ChatGoogleGenerativeAI for the LCEL chain
        llm = get_langchain_chat_model()

        self._chain = (
            {
                "context": itemgetter("question") | self._retriever | RunnableLambda(format_docs),
                "question": itemgetter("question"),
            }
            | RAG_PROMPT
            | llm
            | StrOutputParser()
        )

        logger.info("LCEL chain built successfully")

    def retrieve(
        self,
        query: str,
        top_k: int = config.RAG_TOP_K,
    ) -> list[tuple[str, float]]:
        """
        Retrieve relevant chunks for a query.

        Delegates to FAISSManager.search which uses LangChain's
        similarity_search_with_score under the hood.

        Args:
            query: User query
            top_k: Number of results to return

        Returns:
            List of (chunk_text, similarity_score) tuples
        """
        try:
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
        Answer a question using RAG via the LCEL chain.

        Attempts the LangChain LCEL chain first.
        On failure (e.g. quota exceeded), falls back to the original
        GeminiService.generate_response() preserving the existing fallback
        chain (Gemini → Together AI → OpenAI).

        Args:
            query: User question
            top_k: Number of chunks to retrieve
            temperature: LLM temperature

        Returns:
            Tuple of (answer, source_chunks)
        """
        try:
            if self._chain is None:
                logger.warning("LCEL chain not available, rebuilding")
                self._build_lcel_chain()

            # Use LCEL chain if available
            if self._chain is not None:
                retrieved = self.retrieve(query, top_k)
                if not retrieved:
                    return "I couldn't find this information inside the uploaded video.", []

                source_chunks = [chunk for chunk, _ in retrieved]

                # Invoke the LCEL chain
                answer = self._chain.invoke({"question": query})

                if answer:
                    return answer, source_chunks

                logger.warning("LCEL chain returned empty answer, falling back")
            else:
                retrieved = self.retrieve(query, top_k)
                source_chunks = [chunk for chunk, _ in retrieved] if retrieved else []

            # Fallback: use the original GeminiService (preserves fallback chain)
            retrieved = self.retrieve(query, top_k)
            if not retrieved:
                return "I couldn't find this information inside the uploaded video.", []

            source_chunks = [chunk for chunk, _ in retrieved]
            context = "\n\n".join(source_chunks)

            answer = self.gemini.generate_response(
                prompt=f"CONTEXT:\n{context}\n\nQUESTION: {query}\n\n"
                       "Please provide a clear and helpful answer based only on the provided context.",
                system_prompt=config.RAG_SYSTEM_PROMPT,
                temperature=temperature,
                max_tokens=1000,
            )

            return answer, source_chunks

        except Exception as e:
            logger.error(f"Error answering question with LCEL: {e}")
            # Ultimate fallback to original approach
            try:
                retrieved = self.retrieve(query, top_k)
                if not retrieved:
                    return "I couldn't find this information inside the uploaded video.", []

                source_chunks = [chunk for chunk, _ in retrieved]
                context = "\n\n".join(source_chunks)

                answer = self.gemini.generate_response(
                    prompt=f"CONTEXT:\n{context}\n\nQUESTION: {query}\n\n"
                           "Please provide a clear and helpful answer based only on the provided context.",
                    system_prompt=config.RAG_SYSTEM_PROMPT,
                    temperature=temperature,
                    max_tokens=1000,
                )
                return answer, source_chunks
            except Exception as fallback_e:
                logger.error(f"Fallback also failed: {fallback_e}")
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
                self._build_lcel_chain()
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
        self._chain = None
        self._retriever = None
        logger.info("Cleared RAG Pipeline")


def get_rag_pipeline() -> RAGPipeline:
    """Get or create RAG pipeline instance."""
    if not hasattr(get_rag_pipeline, "_instance"):
        get_rag_pipeline._instance = RAGPipeline()
    return get_rag_pipeline._instance
