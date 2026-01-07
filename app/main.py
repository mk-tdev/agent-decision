from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from app.routers import router
from app.config import settings
from app.services import get_document_loader, get_rag_service, get_reasoning_router, get_agent_workflow
from app.utils import export_graphs_on_startup
import uvicorn
import logging

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(_app: FastAPI):
    """
    Startup and shutdown events for the application.
    Automatically loads documents when the app starts.
    """
    # Startup
    logger.info("Starting Agent Decision Backend...")

    # Initialize services
    logger.info("Initializing services...")
    reasoning_router = get_reasoning_router()
    agent_workflow = get_agent_workflow()
    rag_service = get_rag_service()

    # Export graph visualizations
    try:
        logger.info("Exporting workflow graph visualizations...")
        export_graphs_on_startup(reasoning_router, agent_workflow, rag_service)
    except Exception as e:
        logger.warning(f"⚠️  Could not export graphs: {e}")
        logger.info("Continuing without graph export...")

    # Load documents if enabled
    if settings.auto_load_documents:
        try:
            logger.info("Auto-loading documents enabled. Loading documents...")

            # Get document loader
            doc_loader = get_document_loader()

            # Load and process documents
            stats, chunked_docs = doc_loader.process_and_load()

            if chunked_docs:
                # Add documents to RAG vector store
                rag_service.add_documents(chunked_docs)
                logger.info(f"✅ Successfully loaded {stats['documents_loaded']} documents "
                          f"({stats['chunks_created']} chunks) from {stats['files_processed']} files")
            else:
                logger.info("ℹ️  No documents found. Place documents in the ./documents directory.")

        except Exception as e:
            logger.error(f"❌ Error loading documents: {e}")
    else:
        logger.info("Auto-loading documents is disabled.")

    logger.info(f"🚀 Server ready at http://{settings.host}:{settings.port}")
    logger.info(f"📚 API docs: http://{settings.host}:{settings.port}/docs")
    logger.info(f"📊 Workflow graphs: ./graphs/")

    yield

    # Shutdown
    logger.info("Shutting down Agent Decision Backend...")


# Create FastAPI app with lifespan
app = FastAPI(
    title="Agent Decision Backend",
    description="Intelligent routing system using reasoning models to route between agentic workflows and RAG Q&A",
    version="0.1.0",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan
)

# Configure CORS for frontend integration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Update with your frontend URL in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(router)


@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Agent Decision Backend API",
        "version": "0.1.0",
        "docs": "/docs",
        "health": "/api/v1/health"
    }


if __name__ == "__main__":
    uvicorn.run(
        "app.main:app",
        host=settings.host,
        port=settings.port,
        reload=settings.debug
    )
