import os
from pathlib import Path
from typing import List, Dict, Any
from langchain_core.documents import Document
from langchain_community.document_loaders import (
    TextLoader,
    PyPDFLoader,
    CSVLoader,
    JSONLoader,
)
from langchain.text_splitter import RecursiveCharacterTextSplitter
from app.config import settings
import logging

logger = logging.getLogger(__name__)


class DocumentLoaderService:
    """
    Service to automatically load and process documents from a directory
    """

    def __init__(self):
        self.documents_dir = Path(settings.documents_directory)
        self.supported_extensions = settings.supported_extensions
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=settings.chunk_size,
            chunk_overlap=settings.chunk_overlap,
            length_function=len,
            separators=["\n\n", "\n", " ", ""]
        )

    def ensure_documents_directory(self) -> None:
        """Create documents directory if it doesn't exist"""
        self.documents_dir.mkdir(parents=True, exist_ok=True)
        logger.info(f"Documents directory ensured at: {self.documents_dir}")

    def load_file(self, file_path: Path) -> List[Document]:
        """
        Load a single file based on its extension

        Args:
            file_path: Path to the file

        Returns:
            List of Document objects
        """
        try:
            extension = file_path.suffix.lower()

            if extension == ".txt" or extension == ".md":
                loader = TextLoader(str(file_path), encoding="utf-8")
                documents = loader.load()

            elif extension == ".pdf":
                loader = PyPDFLoader(str(file_path))
                documents = loader.load()

            elif extension == ".csv":
                loader = CSVLoader(str(file_path))
                documents = loader.load()

            elif extension == ".json":
                loader = JSONLoader(
                    str(file_path),
                    jq_schema=".[]",
                    text_content=False
                )
                documents = loader.load()

            else:
                logger.warning(f"Unsupported file type: {extension} for {file_path}")
                return []

            # Add source metadata
            for doc in documents:
                doc.metadata["source"] = str(file_path)
                doc.metadata["file_name"] = file_path.name
                doc.metadata["file_type"] = extension

            logger.info(f"Loaded {len(documents)} documents from {file_path.name}")
            return documents

        except Exception as e:
            logger.error(f"Error loading file {file_path}: {e}")
            return []

    def load_all_documents(self) -> List[Document]:
        """
        Load all documents from the documents directory

        Returns:
            List of all loaded Document objects
        """
        all_documents = []

        if not self.documents_dir.exists():
            logger.warning(f"Documents directory does not exist: {self.documents_dir}")
            return all_documents

        # Walk through all files in the directory
        for file_path in self.documents_dir.rglob("*"):
            if file_path.is_file() and file_path.suffix.lower() in self.supported_extensions:
                documents = self.load_file(file_path)
                all_documents.extend(documents)

        logger.info(f"Loaded total of {len(all_documents)} documents from {self.documents_dir}")
        return all_documents

    def split_documents(self, documents: List[Document]) -> List[Document]:
        """
        Split documents into chunks

        Args:
            documents: List of documents to split

        Returns:
            List of chunked documents
        """
        if not documents:
            return []

        split_docs = self.text_splitter.split_documents(documents)
        logger.info(f"Split {len(documents)} documents into {len(split_docs)} chunks")
        return split_docs

    def process_and_load(self) -> Dict[str, Any]:
        """
        Load, process, and return statistics about loaded documents

        Returns:
            Dictionary with loading statistics
        """
        logger.info("Starting document loading process...")

        # Ensure directory exists
        self.ensure_documents_directory()

        # Load all documents
        documents = self.load_all_documents()

        if not documents:
            logger.warning("No documents found to load")
            return {
                "success": True,
                "documents_loaded": 0,
                "chunks_created": 0,
                "files_processed": 0,
                "message": "No documents found in the documents directory"
            }

        # Split documents into chunks
        chunked_documents = self.split_documents(documents)

        # Get unique file count
        unique_files = len(set(doc.metadata.get("file_name", "unknown") for doc in documents))

        stats = {
            "success": True,
            "documents_loaded": len(documents),
            "chunks_created": len(chunked_documents),
            "files_processed": unique_files,
            "message": f"Successfully loaded {len(documents)} documents from {unique_files} files"
        }

        logger.info(f"Document loading complete: {stats}")
        return stats, chunked_documents

    def get_document_stats(self) -> Dict[str, Any]:
        """
        Get statistics about documents in the directory

        Returns:
            Dictionary with document statistics
        """
        if not self.documents_dir.exists():
            return {
                "directory_exists": False,
                "total_files": 0,
                "supported_files": 0,
                "file_types": {}
            }

        all_files = list(self.documents_dir.rglob("*"))
        supported_files = [f for f in all_files if f.is_file() and f.suffix.lower() in self.supported_extensions]

        # Count by file type
        file_types = {}
        for file in supported_files:
            ext = file.suffix.lower()
            file_types[ext] = file_types.get(ext, 0) + 1

        return {
            "directory_exists": True,
            "directory_path": str(self.documents_dir),
            "total_files": len([f for f in all_files if f.is_file()]),
            "supported_files": len(supported_files),
            "file_types": file_types,
            "supported_extensions": self.supported_extensions
        }


# Singleton instance
_loader_instance = None


def get_document_loader() -> DocumentLoaderService:
    """Get or create the document loader singleton"""
    global _loader_instance
    if _loader_instance is None:
        _loader_instance = DocumentLoaderService()
    return _loader_instance
