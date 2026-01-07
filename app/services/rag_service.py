from typing import List, Dict, Any, TypedDict, Annotated
from langchain_ollama import ChatOllama
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_community.vectorstores import Chroma
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.documents import Document
from langchain_core.output_parsers import StrOutputParser
from langgraph.graph import StateGraph, END
from app.config import settings
from app.models.schemas import RAGResponse
import os
import operator


class RAGState(TypedDict):
    """State for the RAG workflow graph"""
    question: str
    retrieved_docs: Annotated[List[Document], operator.add]
    context: str
    answer: str
    sources: List[str]
    relevance_scores: List[float]
    metadata: Dict[str, Any]


class RAGService:
    """
    RAG (Retrieval-Augmented Generation) service using LangGraph for stateful workflow.
    """

    def __init__(self):
        # Initialize embeddings
        self.embeddings = HuggingFaceEmbeddings(
            model_name=settings.embedding_model,
            model_kwargs={'device': 'cpu'},
            encode_kwargs={'normalize_embeddings': True}
        )

        # Initialize LLM
        self.llm = ChatOllama(
            model=settings.agent_model,
            base_url=settings.ollama_base_url,
            temperature=0.3,
        )

        # Initialize or load vector store
        self.vector_store = self._initialize_vector_store()

        # Build LangGraph workflow
        self.graph = self._build_graph()

    def _initialize_vector_store(self) -> Chroma:
        """Initialize or load the Chroma vector store"""
        persist_directory = settings.chroma_persist_directory

        # Create directory if it doesn't exist
        os.makedirs(persist_directory, exist_ok=True)

        # Check if vector store exists
        if os.path.exists(os.path.join(persist_directory, "chroma.sqlite3")):
            # Load existing vector store
            vector_store = Chroma(
                persist_directory=persist_directory,
                embedding_function=self.embeddings
            )
            print(f"Loaded existing vector store from {persist_directory}")
        else:
            # Create new vector store with sample documents
            sample_docs = [
                Document(
                    page_content="LangChain is a framework for developing applications powered by language models.",
                    metadata={"source": "docs", "topic": "langchain"}
                ),
                Document(
                    page_content="LangGraph is a library for building stateful, multi-actor applications with LLMs.",
                    metadata={"source": "docs", "topic": "langgraph"}
                ),
                Document(
                    page_content="FastAPI is a modern, fast web framework for building APIs with Python based on standard Python type hints.",
                    metadata={"source": "docs", "topic": "fastapi"}
                ),
                Document(
                    page_content="Vector databases store embeddings and enable semantic search for AI applications.",
                    metadata={"source": "docs", "topic": "vector-db"}
                ),
            ]

            vector_store = Chroma.from_documents(
                documents=sample_docs,
                embedding=self.embeddings,
                persist_directory=persist_directory
            )
            print(f"Created new vector store at {persist_directory}")

        return vector_store

    def _build_graph(self) -> StateGraph:
        """Build the RAG workflow using LangGraph"""
        workflow = StateGraph(RAGState)

        # Add nodes
        workflow.add_node("retrieve", self._retrieve_documents)
        workflow.add_node("format_context", self._format_context)
        workflow.add_node("generate_answer", self._generate_answer)

        # Define edges
        workflow.set_entry_point("retrieve")
        workflow.add_edge("retrieve", "format_context")
        workflow.add_edge("format_context", "generate_answer")
        workflow.add_edge("generate_answer", END)

        return workflow.compile()

    def _retrieve_documents(self, state: RAGState) -> RAGState:
        """
        Node 1: Retrieve relevant documents from vector store
        """
        question = state["question"]

        # Create retriever
        retriever = self.vector_store.as_retriever(
            search_type="similarity",
            search_kwargs={"k": 4}
        )

        # Retrieve documents
        retrieved_docs = retriever.get_relevant_documents(question)

        # Calculate relevance scores (placeholder - in production, use actual similarity scores)
        relevance_scores = [0.9, 0.85, 0.8, 0.75][:len(retrieved_docs)]

        # Extract sources
        sources = [doc.metadata.get("source", "unknown") for doc in retrieved_docs]

        state["retrieved_docs"] = retrieved_docs
        state["relevance_scores"] = relevance_scores
        state["sources"] = sources

        return state

    def _format_context(self, state: RAGState) -> RAGState:
        """
        Node 2: Format retrieved documents into context
        """
        retrieved_docs = state["retrieved_docs"]

        # Format documents into a single context string
        context = "\n\n".join([
            f"[Source: {doc.metadata.get('source', 'unknown')}]\n{doc.page_content}"
            for doc in retrieved_docs
        ])

        state["context"] = context

        return state

    def _generate_answer(self, state: RAGState) -> RAGState:
        """
        Node 3: Generate answer using LLM with context
        """
        question = state["question"]
        context = state["context"]

        # Create prompt
        template = """You are a helpful assistant answering questions based on the provided context.

Context:
{context}

Question: {question}

Instructions:
- Answer based ONLY on the information in the context
- If the context doesn't contain relevant information, say "I don't have enough information to answer this question."
- Be concise and accurate
- Cite the sources when possible

Answer:"""

        prompt = ChatPromptTemplate.from_template(template)

        # Create chain
        chain = prompt | self.llm | StrOutputParser()

        # Generate answer
        answer = chain.invoke({
            "context": context,
            "question": question
        })

        state["answer"] = answer

        return state

    def query(self, question: str, metadata: Dict[str, Any] = None) -> RAGResponse:
        """
        Query the RAG system using LangGraph workflow

        Args:
            question: User's question
            metadata: Optional metadata

        Returns:
            RAGResponse with answer and sources
        """
        # Initialize state
        initial_state: RAGState = {
            "question": question,
            "retrieved_docs": [],
            "context": "",
            "answer": "",
            "sources": [],
            "relevance_scores": [],
            "metadata": metadata or {}
        }

        # Run the graph
        final_state = self.graph.invoke(initial_state)

        return RAGResponse(
            answer=final_state["answer"],
            sources=final_state["sources"],
            relevance_scores=final_state["relevance_scores"],
            metadata=final_state["metadata"]
        )

    def add_documents(self, documents: List[Document]) -> None:
        """
        Add documents to the vector store

        Args:
            documents: List of Document objects to add
        """
        self.vector_store.add_documents(documents)
        print(f"Added {len(documents)} documents to vector store")

    def add_texts(self, texts: List[str], metadatas: List[Dict[str, Any]] = None) -> None:
        """
        Add texts to the vector store

        Args:
            texts: List of text strings to add
            metadatas: Optional list of metadata dictionaries
        """
        self.vector_store.add_texts(texts=texts, metadatas=metadatas)
        print(f"Added {len(texts)} texts to vector store")

    def get_graph(self):
        """Get the compiled LangGraph workflow for visualization"""
        return self.graph


# Singleton instance
_rag_instance = None


def get_rag_service() -> RAGService:
    """Get or create the RAG service singleton"""
    global _rag_instance
    if _rag_instance is None:
        _rag_instance = RAGService()
    return _rag_instance
