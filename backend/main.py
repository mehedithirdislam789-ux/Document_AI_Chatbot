from contextlib import asynccontextmanager
from uuid import uuid4
from pathlib import Path

import hashlib
import logging

from fastapi import (
    FastAPI,
    UploadFile,
    HTTPException
)

from sqlalchemy import select, delete

from backend.core.config import (
    DATA_ROOT,
    MAX_BYTES
)

from backend.database.connection import (
    Session,
    initialize
)

from backend.database.models import (
    Document,
    Conversation,
    Message
)

from backend.schemas.chat_schema import Question

from backend.services.pdf_service import extract_pages
from backend.services.chunking_service import chunk_pages

from backend.services.vector_service import (
    index_document,
    delete_document,
    retrieve
)

from backend.services.llm_service import answer


logging.basicConfig(
    filename=str(DATA_ROOT / "Logs/backend.log"),
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s"
)

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app):

    initialize()

    logger.info("Database initialized.")

    yield


app = FastAPI(
    title="Document AI Chatbot",
    version="1.0.0",
    lifespan=lifespan
)


@app.get("/health")
def health():

    return {
        "status": "ok",
        "application": "Document AI Chatbot"
    }


@app.get("/documents")
def documents():

    with Session() as db:

        return [
            {
                "id": document.id,
                "name": document.name
            }
            for document in db.scalars(
                select(Document).order_by(Document.name)
            )
        ]


@app.post("/documents/upload")
def upload(file: UploadFile):

    name = Path(file.filename or "").name

    if not name.lower().endswith(".pdf"):

        raise HTTPException(
            status_code=400,
            detail="Only PDF files are supported."
        )

    data = file.file.read(MAX_BYTES + 1)

    if len(data) > MAX_BYTES:

        raise HTTPException(
            status_code=413,
            detail="PDF exceeds the 25 MiB limit."
        )

    digest = hashlib.sha256(data).hexdigest()

    doc_id = str(uuid4())

    path = (
        DATA_ROOT
        / "Documents"
        / f"{doc_id}.pdf"
    )

    with Session() as db:

        existing = db.scalar(
            select(Document).where(
                Document.digest == digest
            )
        )

        if existing:

            raise HTTPException(
                status_code=409,
                detail="This document already exists."
            )

        indexing_started = False

        try:

            pages = extract_pages(data)

            chunks = list(chunk_pages(pages))

            if not chunks:
                raise ValueError("No readable document content.")

            indexing_started = True

            index_document(doc_id, chunks)

            path.write_bytes(data)

            db.add(
                Document(
                    id=doc_id,
                    name=name,
                    digest=digest
                )
            )

            db.commit()

            logger.info(
                "Document processed: %s",
                doc_id
            )

        except Exception as error:

            db.rollback()

            if indexing_started:

                try:
                    delete_document(doc_id)

                except Exception:
                    logger.exception("Vector cleanup failed.")

            path.unlink(missing_ok=True)

            logger.exception("Document processing failed.")

            raise HTTPException(
                status_code=400,
                detail=f"Processing failed: {error}"
            ) from error

    return {
        "id": doc_id,
        "name": name,
        "chunks": len(chunks),
        "status": "processed"
    }


@app.delete("/documents/{doc_id}")
def remove(doc_id: str):

    with Session() as db:

        document = db.get(Document, doc_id)

        if not document:

            raise HTTPException(
                status_code=404,
                detail="Document not found."
            )

        try:

            delete_document(doc_id)

            (
                DATA_ROOT
                / "Documents"
                / f"{document.id}.pdf"
            ).unlink(missing_ok=True)

            db.delete(document)

            db.commit()

        except Exception as error:

            db.rollback()

            logger.exception("Document deletion failed.")

            raise HTTPException(
                status_code=500,
                detail="Document deletion failed."
            ) from error

    return {
        "status": "deleted"
    }


@app.get("/conversations")
def conversations():

    with Session() as db:

        return [
            {
                "id": conversation.id,
                "title": conversation.title
            }
            for conversation in db.scalars(
                select(Conversation)
            )
        ]


@app.get("/conversations/{cid}/messages")
def messages(cid: str):

    with Session() as db:

        return [
            {
                "role": message.role,
                "content": message.content,
                "sources": message.sources
            }
            for message in db.scalars(
                select(Message)
                .where(
                    Message.conversation_id == cid
                )
                .order_by(Message.id)
            )
        ]


@app.delete("/conversations/{cid}")
def remove_chat(cid: str):

    with Session() as db:

        db.execute(
            delete(Conversation).where(
                Conversation.id == cid
            )
        )

        db.commit()

    return {
        "status": "deleted"
    }


@app.post("/chat/ask")
def ask(q: Question):

    question = q.question.strip()

    if not question:

        raise HTTPException(
            status_code=400,
            detail="Question cannot be empty."
        )

    with Session() as db:

        docs = {
            document.id: document.name
            for document in db.scalars(
                select(Document)
            )
        }

        ids = (
            list(docs)
            if q.document_ids is None
            else [
                doc_id
                for doc_id in q.document_ids
                if doc_id in docs
            ]
        )

        cid = q.conversation_id or str(uuid4())

        if (
            q.conversation_id
            and not db.get(Conversation, cid)
        ):

            raise HTTPException(
                status_code=404,
                detail="Conversation not found."
            )

        try:

            chunks = retrieve(question, ids)

            text, refs = answer(
                question,
                chunks,
                q.language
            )

        except Exception as error:

            logger.exception("AI processing failed.")

            raise HTTPException(
                status_code=503,
                detail=(
                    "AI processing failed. "
                    "Check Ollama and the embedding model."
                )
            ) from error

        sources = [
            {
                "document": docs[ref["document_id"]],
                "page": ref["page"],
                "excerpt": ref["text"]
            }
            for ref in refs
        ]

        if not q.conversation_id:

            db.add(
                Conversation(
                    id=cid,
                    title=question[:80]
                )
            )

            db.flush()

        db.add_all([
            Message(
                conversation_id=cid,
                role="user",
                content=question,
                sources=[]
            ),
            Message(
                conversation_id=cid,
                role="assistant",
                content=text,
                sources=sources
            )
        ])

        db.commit()

        return {
            "conversation_id": cid,
            "answer": text,
            "sources": sources
        }