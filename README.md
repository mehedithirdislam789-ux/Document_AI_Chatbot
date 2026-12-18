# Document AI Chatbot

## Version

1.0.0

## Overview

Document AI Chatbot is a local artificial
intelligence application based on
Retrieval-Augmented Generation (RAG).

It enables users to upload PDF documents,
extract information and ask questions
based on document content.

## Features

- Multiple PDF uploads
- Text-based PDF extraction
- Scanned PDF recognition
- English and German OCR
- Document chunking
- Multilingual embeddings
- Semantic similarity search
- Local AI question answering
- Document source references
- PDF page references
- Persistent conversation history
- Document management
- Selected-document search
- All-document search
- English and German interface
- Aurora Glass dark theme
- Automatic SQLite initialization
- Windows application launcher
- Windows installer configuration

## Technology Stack

- Python 3.12
- Streamlit
- FastAPI
- SQLite
- SQLAlchemy
- Pydantic
- ChromaDB
- Ollama
- Qwen2.5 3B
- Sentence Transformers
- Multilingual E5 Small
- PyPDF
- PyMuPDF
- Tesseract OCR
- PyInstaller
- Inno Setup
- Git and GitHub

## Architecture

PDF Upload
    -> PDF Extraction
    -> OCR
    -> Document Chunking
    -> Embedding Generation
    -> Vector Database
    -> Semantic Retrieval
    -> Language Model
    -> Answer with Sources

## Database

SQLite stores document metadata,
conversations, questions, answers
and source references.

ChromaDB stores document chunks,
embedding vectors and page metadata.

## Application Storage

D:/Document_AI_Chatbot_Data/

- Database/
- Documents/
- VectorDB/
- Models/
- Logs/
- Temp/
- Cache/

## Local Services

Frontend:
http://127.0.0.1:8501

Backend:
http://127.0.0.1:8000

API Documentation:
http://127.0.0.1:8000/docs

Ollama:
http://127.0.0.1:11434

## External Requirements

- Python 3.12
- Ollama
- Qwen2.5 3B
- Tesseract OCR
- English OCR language data
- German OCR language data

## Security

The application is intended for
single-user local operation.

No paid AI API key is required.

Private documents and database files
are stored separately from source code.

Do not expose the backend publicly.

## Limitations

- Maximum PDF size: 25 MiB.
- Maximum PDF length: 500 pages.
- OCR accuracy depends on document quality.
- AI answers require verification.
- Chat history is stored but previous
  messages are not included in AI prompts.
- Source validation does not guarantee
  factual accuracy.
- Deleted document excerpts may remain
  in historical conversations.
- Database migrations are not implemented.
- The installer requires external programs
  and an existing Python installation.
- Full integration testing is pending.

## Development Environment

Windows
PyCharm
Python 3.12
PowerShell