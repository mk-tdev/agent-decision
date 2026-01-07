# Document Loading Guide

This guide explains how the automatic document loading feature works and how to manage your documents.

## Overview

The backend automatically loads and processes documents from the `./documents` directory when the application starts. These documents are:
1. Loaded and parsed based on file type
2. Split into chunks for efficient retrieval
3. Embedded and stored in the vector database (ChromaDB)
4. Made available for RAG-based question answering

## Configuration

Document loading is configured in `.env`:

```env
# Enable/disable automatic loading
AUTO_LOAD_DOCUMENTS=True

# Directory containing documents
DOCUMENTS_DIRECTORY=./documents

# Text splitting parameters
CHUNK_SIZE=1000          # Characters per chunk
CHUNK_OVERLAP=200        # Overlap between chunks
```

## Supported File Types

The system supports the following file formats:

- **Text files**: `.txt`, `.md`
- **PDF files**: `.pdf`
- **CSV files**: `.csv`
- **JSON files**: `.json`

## How to Add Documents

### Method 1: Place Files in Documents Directory

1. Create or copy your files to the `./documents` directory:
   ```bash
   cp /path/to/your/document.pdf ./documents/
   ```

2. Restart the application:
   ```bash
   python run.py
   ```

3. The application will automatically:
   - Detect new files
   - Load and process them
   - Add them to the vector store

### Method 2: Add Documents Programmatically

You can also add documents via the API or programmatically:

```python
from app.services import get_rag_service
from langchain_core.documents import Document

rag = get_rag_service()

# Add single document
doc = Document(
    page_content="Your content here",
    metadata={"source": "manual", "topic": "example"}
)
rag.add_documents([doc])

# Add multiple texts
texts = ["Text 1", "Text 2", "Text 3"]
metadatas = [
    {"source": "api", "type": "faq"},
    {"source": "api", "type": "faq"},
    {"source": "api", "type": "guide"}
]
rag.add_texts(texts, metadatas)
```

## Document Organization

### Recommended Directory Structure

```
documents/
├── guides/
│   ├── getting_started.md
│   └── advanced_features.md
├── faqs/
│   ├── common_questions.txt
│   └── troubleshooting.txt
├── technical/
│   ├── api_reference.pdf
│   └── architecture.md
└── data/
    ├── products.csv
    └── metadata.json
```

### Metadata Best Practices

Documents automatically get metadata:
- `source`: Full file path
- `file_name`: Name of the file
- `file_type`: File extension

You can add custom metadata by modifying the loader or adding programmatically.

## Document Processing

### Text Splitting

Documents are split into chunks to:
- Fit within embedding model limits
- Improve retrieval precision
- Balance context and relevance

**Chunk Size**: Default 1000 characters
- Smaller chunks: More precise, less context
- Larger chunks: More context, less precise

**Chunk Overlap**: Default 200 characters
- Ensures continuity across chunks
- Prevents information loss at boundaries

### Example Processing Flow

```
Original Document (5000 chars)
         ↓
Split into Chunks
         ↓
Chunk 1 (0-1000)
Chunk 2 (800-1800)    ← 200 char overlap
Chunk 3 (1600-2600)   ← 200 char overlap
Chunk 4 (2400-3400)   ← 200 char overlap
Chunk 5 (3200-4200)   ← 200 char overlap
Chunk 6 (4000-5000)   ← 200 char overlap
         ↓
Generate Embeddings
         ↓
Store in Vector Database
```

## Viewing Document Statistics

Check what documents are loaded via the logs when starting the app:

```
INFO - Starting Agent Decision Backend...
INFO - Auto-loading documents enabled. Loading documents...
INFO - Loaded 3 documents from sample_langchain.md
INFO - Loaded 2 documents from sample_rag.txt
INFO - Split 5 documents into 12 chunks
INFO - ✅ Successfully loaded 5 documents (12 chunks) from 2 files
```

## Monitoring and Debugging

### Enable Debug Logging

Set in `.env`:
```env
DEBUG=True
```

### Check Document Loading Status

The startup logs will show:
- Number of files processed
- Number of documents loaded
- Number of chunks created
- Any errors encountered

### Common Issues

**No documents loaded:**
- Check that files exist in `./documents` directory
- Verify file extensions are supported
- Check file permissions

**Parsing errors:**
- Ensure files are not corrupted
- Check file encoding (should be UTF-8)
- Verify PDF files are text-based (not scanned images)

**Memory issues:**
- Reduce `CHUNK_SIZE` for large documents
- Process documents in batches
- Increase system memory

## Updating Documents

### To Update Existing Documents:

1. **Replace files** in the `./documents` directory
2. **Delete vector store**:
   ```bash
   rm -rf ./chroma_db
   ```
3. **Restart application**:
   ```bash
   python run.py
   ```

The system will rebuild the vector store with updated documents.

### Incremental Updates

For production systems, consider:
- Tracking document versions with metadata
- Implementing delta updates
- Using document IDs for targeted updates
- Maintaining a document registry

## Performance Considerations

### For Large Document Collections:

1. **Increase chunk size** for fewer chunks:
   ```env
   CHUNK_SIZE=2000
   ```

2. **Use selective loading** by organizing documents:
   - Load only relevant directories
   - Filter by file type
   - Implement lazy loading

3. **Optimize embeddings**:
   - Use faster embedding models
   - Batch embedding generation
   - Cache embeddings

4. **Database optimization**:
   - Regular cleanup of old documents
   - Optimize vector store indices
   - Monitor database size

## Integration with RAG

Once documents are loaded, they're automatically available for RAG queries:

```python
# Query via API
POST /api/v1/query
{
  "query": "What is LangChain?"
}

# The reasoning router will determine if this should use RAG
# If routed to RAG, the system will:
# 1. Search vector store for relevant chunks
# 2. Retrieve top-k most similar chunks
# 3. Use them as context for generating response
# 4. Return answer with source attribution
```

## Security Considerations

1. **Validate file types** before loading
2. **Sanitize file names** to prevent path traversal
3. **Limit file sizes** to prevent DoS
4. **Scan for malware** in uploaded files
5. **Implement access controls** for sensitive documents
6. **Encrypt sensitive data** in vector store

## Advanced Usage

### Custom Document Loaders

Create custom loaders in `app/services/document_loader.py`:

```python
def load_custom_format(self, file_path: Path) -> List[Document]:
    """Load documents from custom format"""
    # Your custom loading logic
    pass
```

### Pre-processing Pipeline

Add pre-processing before embedding:
- Remove headers/footers
- Clean formatting
- Extract specific sections
- Normalize text

### Post-processing

Add post-processing after retrieval:
- Re-rank results
- Filter by metadata
- Combine chunks
- Add citations

## Troubleshooting Guide

### Problem: Documents not loading

**Solution:**
- Verify `AUTO_LOAD_DOCUMENTS=True`
- Check file permissions
- Ensure supported file types
- Check application logs

### Problem: Poor retrieval quality

**Solution:**
- Adjust chunk size and overlap
- Improve document quality
- Add better metadata
- Use hybrid search
- Implement re-ranking

### Problem: High memory usage

**Solution:**
- Reduce chunk size
- Process in batches
- Use efficient embedding models
- Clean up old documents

### Problem: Slow startup

**Solution:**
- Cache embeddings
- Reduce number of documents
- Use faster embedding models
- Load asynchronously

## Best Practices Summary

1. ✅ Organize documents in logical directories
2. ✅ Use descriptive file names
3. ✅ Keep documents updated
4. ✅ Monitor loading logs
5. ✅ Test retrieval quality
6. ✅ Implement proper metadata
7. ✅ Regular maintenance and cleanup
8. ✅ Backup vector store regularly
9. ✅ Document your document sources
10. ✅ Monitor performance metrics
