# Documents Directory

This directory contains documents that are automatically loaded into the RAG (Retrieval-Augmented Generation) system when the application starts.

## Current Documents

This directory includes sample documents to help you get started:

1. **sample_langchain.md** - Information about the LangChain framework
2. **sample_langgraph.md** - Guide to LangGraph for building stateful applications
3. **sample_rag.txt** - Overview of RAG (Retrieval-Augmented Generation)
4. **sample_fastapi.txt** - FastAPI framework documentation

## How to Add Your Documents

Simply place your documents in this directory. Supported formats:

- **Text files**: `.txt`, `.md`
- **PDF files**: `.pdf`
- **CSV files**: `.csv`
- **JSON files**: `.json`

### Example

```bash
# Copy your documents here
cp /path/to/your/document.pdf ./documents/

# Or create new documents
echo "Your content here" > ./documents/my_document.txt
```

## Organization

You can organize documents in subdirectories:

```
documents/
├── guides/
│   └── user_manual.md
├── faqs/
│   └── common_questions.txt
└── technical/
    └── api_reference.pdf
```

## Auto-Loading

When you start the application:

1. All files in this directory are automatically scanned
2. Supported file types are loaded and processed
3. Documents are split into chunks (default: 1000 characters)
4. Chunks are embedded and stored in the vector database
5. The RAG system can then use these documents to answer questions

## Updating Documents

To update documents:

1. Replace or modify files in this directory
2. Delete the vector database: `rm -rf ./chroma_db`
3. Restart the application

The system will rebuild the vector database with your updated documents.

## Testing Document Loading

After starting the application, check the logs:

```
INFO - Loaded 3 documents from sample_langchain.md
INFO - Loaded 2 documents from sample_rag.txt
INFO - Split 5 documents into 12 chunks
INFO - ✅ Successfully loaded 5 documents (12 chunks) from 4 files
```

You can also check via API:

```bash
curl http://localhost:8000/api/v1/documents/stats
```

## Tips

- Use descriptive file names
- Keep documents focused on specific topics
- Remove sample documents if not needed
- Add metadata-rich documents for better retrieval
- Test retrieval quality after adding new documents

## For More Information

See [DOCUMENT_LOADING.md](../DOCUMENT_LOADING.md) for detailed documentation on document loading and management.
