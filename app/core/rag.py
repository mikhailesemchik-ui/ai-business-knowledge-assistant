"""RAG pipeline for document indexing and question answering."""

import time
from pathlib import Path
from typing import Any, Optional
from uuid import UUID

from langchain_text_splitters import RecursiveCharacterTextSplitter

from app.core.llm import LLMClient
from app.parsers import get_parser
from app.storage.models import AnswerResponse, DocumentChunk, SourceReference
from app.storage.vectorstore import VectorStoreManager


class RAGPipeline:
    """RAG pipeline for document indexing and question answering."""

    def __init__(
        self,
        vector_store: VectorStoreManager,
        llm_client: LLMClient,
        chunk_size: int = 1000,
        chunk_overlap: int = 200,
    ):
        """
        Initialize RAG pipeline.

        Args:
            vector_store: Vector store manager
            llm_client: LLM client
            chunk_size: Size of text chunks
            chunk_overlap: Overlap between chunks
        """
        self.vector_store = vector_store
        self.llm_client = llm_client
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap,
            separators=["\n\n", "\n", ". ", " ", ""],
        )

    def chunk_text(
        self, text: str, doc_metadata: dict[str, Any]
    ) -> list[DocumentChunk]:
        """
        Split text into chunks with metadata.

        Args:
            text: Full document text
            doc_metadata: Document metadata (doc_id, filename, etc.)

        Returns:
            List of DocumentChunk objects
        """
        # Split text
        text_chunks = self.text_splitter.split_text(text)

        # Create DocumentChunk objects
        chunks = []
        for i, chunk_text in enumerate(text_chunks):
            chunk = DocumentChunk(
                doc_id=doc_metadata["doc_id"],
                content=chunk_text,
                chunk_index=i,
                page_number=doc_metadata.get("page_number"),
                metadata={
                    "doc_name": doc_metadata.get("doc_name", ""),
                    "file_type": doc_metadata.get("file_type", ""),
                },
            )
            chunks.append(chunk)

        return chunks

    async def delete_document(self, doc_id: UUID) -> bool:
        """
        Delete all chunks for a document from the vector store.

        Args:
            doc_id: Document UUID to delete

        Returns:
            True if deletion was successful

        Raises:
            ValueError: If vector store is not initialized
        """
        self.vector_store.delete_by_doc_id(str(doc_id))
        return True

    async def index_document(
        self,
        doc_id: UUID,
        file_path: Path,
        file_type: str,
        filename: str,
    ) -> int:
        """
        Parse, chunk, and index a document.

        Args:
            doc_id: Document UUID
            file_path: Path to document file
            file_type: File extension (pdf, docx, txt, md)
            filename: Original filename

        Returns:
            Number of chunks created

        Raises:
            ValueError: If parsing fails
        """
        # Get appropriate parser
        parser = get_parser(file_type)

        # Parse document
        parsed = parser.parse_with_metadata(file_path)
        content = parsed["content"]
        parse_metadata = parsed["metadata"]

        # Prepare metadata for chunking
        doc_metadata = {
            "doc_id": doc_id,
            "doc_name": filename,
            "file_type": file_type,
        }

        # Chunk text
        chunks = self.chunk_text(content, doc_metadata)

        if not chunks:
            raise ValueError(f"No chunks created for document {filename}")

        # Prepare for vector store
        texts = [chunk.content for chunk in chunks]
        metadatas = []
        for i, chunk in enumerate(chunks):
            metadata = {
                "doc_id": str(chunk.doc_id),
                "doc_name": filename,
                "chunk_index": i,
                "file_type": file_type,
            }
            # Add page number if available
            if "pages" in parse_metadata and i < len(parse_metadata["pages"]):
                metadata["page_number"] = parse_metadata["pages"][i].get("page_number")
            metadatas.append(metadata)

        # Add to vector store
        self.vector_store.add_documents(texts, metadatas)

        return len(chunks)

    async def ask(
        self,
        question: str,
        doc_ids: Optional[list[UUID]] = None,
        top_k: int = 5,
        temperature: float = 0.0,
    ) -> AnswerResponse:
        """
        Answer question using RAG.

        Args:
            question: User question
            doc_ids: Optional list of document IDs to filter
            top_k: Number of chunks to retrieve
            temperature: LLM temperature (0.0-1.0)

        Returns:
            AnswerResponse with answer and sources
        """
        start_time = time.time()

        # Prepare filter if doc_ids provided
        filter_dict: Optional[dict[str, Any]] = None
        if doc_ids:
            # Chroma expects doc_id as string
            doc_ids_str = [str(doc_id) for doc_id in doc_ids]
            if len(doc_ids_str) == 1:
                filter_dict = {"doc_id": doc_ids_str[0]}
            else:
                # For multiple IDs, Chroma uses $in operator
                filter_dict = {"doc_id": {"$in": doc_ids_str}}

        # Retrieve relevant chunks
        results = self.vector_store.similarity_search(
            query=question, k=top_k, filter_dict=filter_dict
        )

        if not results:
            # No relevant documents found
            return AnswerResponse(
                answer=(
                    "I don't have enough information to answer this question. "
                    "Please make sure relevant documents have been uploaded."
                ),
                sources=[],
                processing_time=time.time() - start_time,
            )

        # Build prompt with contexts
        prompt = self._build_prompt(question, results)

        # Generate answer
        answer = await self.llm_client.agenerate(prompt, temperature=temperature)

        # Format sources
        sources = self._format_sources(results)

        processing_time = time.time() - start_time

        return AnswerResponse(
            answer=answer, sources=sources, processing_time=processing_time
        )

    def _build_prompt(self, question: str, contexts: list[dict[str, Any]]) -> str:
        """
        Build prompt with retrieved contexts.

        Args:
            question: User question
            contexts: List of retrieved context dicts

        Returns:
            Formatted prompt
        """
        # Format contexts
        context_parts = []
        for i, ctx in enumerate(contexts, 1):
            doc_name = ctx["metadata"].get("doc_name", "Unknown")
            content = ctx["document"]
            context_parts.append(f"[Source {i} - {doc_name}]\n{content}")

        contexts_text = "\n\n---\n\n".join(context_parts)

        prompt = f"""You are a helpful assistant answering questions based on provided documents.

Instructions:
1. Answer the question using the context provided below
2. Synthesize information from multiple sources when relevant
3. If the context contains partial or related information, use it to provide the best possible answer
4. Only say you don't have enough information if the context is completely unrelated to the question
5. When citing information, mention which source it came from

Context:
{contexts_text}

Question: {question}

Answer:"""

        return prompt

    def _format_sources(
        self, retrieved_chunks: list[dict[str, Any]]
    ) -> list[SourceReference]:
        """
        Convert retrieved chunks to deduplicated SourceReference objects.

        Multiple chunks from the same document are consolidated into a single
        source reference with the highest relevance score.

        Args:
            retrieved_chunks: List of retrieved chunk dicts

        Returns:
            List of deduplicated SourceReference objects sorted by relevance
        """
        # Group chunks by doc_id, keeping the best one per document
        doc_sources: dict[str, SourceReference] = {}

        for chunk in retrieved_chunks:
            metadata = chunk["metadata"]
            doc_id_str = metadata["doc_id"]
            doc_id = UUID(doc_id_str)
            doc_name = metadata.get("doc_name", "Unknown")
            chunk_text = chunk["document"][:500]  # Limit to 500 chars

            # Distance to relevance score (lower distance = higher relevance)
            # Chroma uses cosine distance, convert to similarity score
            distance = chunk["distance"]
            relevance_score = max(0.0, min(1.0, 1.0 - distance))

            # Keep the source with highest relevance score for each document
            if doc_id_str not in doc_sources:
                doc_sources[doc_id_str] = SourceReference(
                    doc_id=doc_id,
                    doc_name=doc_name,
                    chunk_text=chunk_text,
                    page_number=metadata.get("page_number"),
                    relevance_score=relevance_score,
                )
            elif relevance_score > doc_sources[doc_id_str].relevance_score:
                # Update with more relevant chunk from same document
                doc_sources[doc_id_str] = SourceReference(
                    doc_id=doc_id,
                    doc_name=doc_name,
                    chunk_text=chunk_text,
                    page_number=metadata.get("page_number"),
                    relevance_score=relevance_score,
                )

        # Return deduplicated sources sorted by relevance (highest first)
        return sorted(
            doc_sources.values(),
            key=lambda s: s.relevance_score,
            reverse=True,
        )
