"""Vector store manager for Chroma operations."""

from typing import Any, Optional

import chromadb
from chromadb import Settings as ChromaSettings
from chromadb.api.models.Collection import Collection
from langchain_openai import OpenAIEmbeddings


class VectorStoreManager:
    """Manager for Chroma vector store operations."""

    def __init__(self, persist_directory: str, collection_name: str = "documents"):
        """
        Initialize vector store manager.

        Args:
            persist_directory: Directory for persistent storage
            collection_name: Name of the Chroma collection
        """
        self.persist_directory = persist_directory
        self.collection_name = collection_name
        self.client: Optional[chromadb.ClientAPI] = None
        self.collection: Optional[Collection] = None
        self.embeddings = OpenAIEmbeddings()

    def initialize(self) -> None:
        """Initialize Chroma client and collection."""
        self.client = chromadb.Client(
            ChromaSettings(
                persist_directory=self.persist_directory,
                is_persistent=True,
                anonymized_telemetry=False,
            )
        )
        self.collection = self.client.get_or_create_collection(
            name=self.collection_name
        )

    def add_documents(
        self, texts: list[str], metadatas: list[dict[str, Any]]
    ) -> list[str]:
        """
        Add text chunks to vector store with metadata.

        Args:
            texts: List of text chunks
            metadatas: List of metadata dicts for each chunk

        Returns:
            List of IDs for added documents

        Raises:
            ValueError: If client not initialized
        """
        if not self.collection:
            raise ValueError("Collection not initialized. Call initialize()")

        if len(texts) != len(metadatas):
            raise ValueError("texts and metadatas must have same length")

        # Generate embeddings
        embeddings = self.embeddings.embed_documents(texts)

        # Generate unique IDs using doc_id from metadata
        # Each chunk ID is {doc_id}_chunk_{index} to ensure uniqueness
        ids = []
        for i, metadata in enumerate(metadatas):
            doc_id = metadata.get("doc_id", "unknown")
            ids.append(f"{doc_id}_chunk_{i}")

        # Add to collection
        self.collection.add(
            ids=ids,
            embeddings=embeddings,  # type: ignore[arg-type]
            documents=texts,
            metadatas=metadatas,  # type: ignore[arg-type]
        )

        return ids

    def similarity_search(
        self,
        query: str,
        k: int = 5,
        filter_dict: Optional[dict[str, Any]] = None,
    ) -> list[dict[str, Any]]:
        """
        Perform similarity search with optional metadata filtering.

        Args:
            query: Query text
            k: Number of results to return
            filter_dict: Optional metadata filter (e.g., {"doc_id": "..."})

        Returns:
            List of dicts with keys: document, metadata, distance

        Raises:
            ValueError: If client not initialized
        """
        if not self.collection:
            raise ValueError("Collection not initialized. Call initialize()")

        # Generate query embedding
        query_embedding = self.embeddings.embed_query(query)

        # Query collection
        results = self.collection.query(
            query_embeddings=[query_embedding],  # type: ignore[arg-type]
            n_results=k,
            where=filter_dict,
            include=["documents", "metadatas", "distances"],
        )

        # Format results
        formatted_results = []
        documents = results["documents"]
        metadatas = results["metadatas"]
        distances = results["distances"]
        if documents and documents[0]:
            for i in range(len(documents[0])):
                formatted_results.append(
                    {
                        "document": documents[0][i],
                        "metadata": metadatas[0][i] if metadatas else None,  # type: ignore[index]
                        "distance": distances[0][i] if distances else None,  # type: ignore[index]
                    }
                )

        return formatted_results

    def delete_by_doc_id(self, doc_id: str) -> None:
        """
        Delete all chunks for a given document.

        Args:
            doc_id: Document ID

        Raises:
            ValueError: If client not initialized
        """
        if not self.collection:
            raise ValueError("Collection not initialized. Call initialize()")

        # Delete all chunks with matching doc_id
        self.collection.delete(where={"doc_id": doc_id})

    def get_collection_size(self) -> int:
        """
        Get total number of chunks in collection.

        Returns:
            Number of documents in collection

        Raises:
            ValueError: If client not initialized
        """
        if not self.collection:
            raise ValueError("Collection not initialized. Call initialize()")

        return self.collection.count()

    def reset_collection(self) -> None:
        """
        Delete all documents from collection.

        Warning: This is destructive and cannot be undone!

        Raises:
            ValueError: If client not initialized
        """
        if not self.client or not self.collection:
            raise ValueError("Client not initialized. Call initialize()")

        # Delete collection and recreate
        self.client.delete_collection(name=self.collection_name)
        self.collection = self.client.get_or_create_collection(
            name=self.collection_name
        )
