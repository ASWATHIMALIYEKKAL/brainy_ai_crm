"""BrainyWorks – Knowledge Base Router: Upload docs, create FAQs, semantic search"""
from fastapi import APIRouter, HTTPException, Depends, UploadFile, File, Form
from datetime import datetime
from bson import ObjectId
from app.models.schemas import KBDocCreate, KBSearchRequest
from app.core.database import get_db
from app.core.dependencies import get_current_user
from app.ai.rag_service import index_document, similarity_search
from app.services.scraper import scrape_url

router = APIRouter()


def serialize_doc(d: dict) -> dict:
    return {
        "id": str(d["_id"]),
        "title": d.get("title", ""),
        "content": d.get("content", ""),
        "doc_type": d.get("doc_type", "faq"),
        "file_url": d.get("file_url"),
        "created_at": d.get("created_at"),
    }


@router.get("/docs")
async def list_docs(db=Depends(get_db), current_user=Depends(get_current_user)):
    """List all knowledge base documents for this tenant."""
    docs = await db.knowledge_base_docs.find({"tenant_id": current_user["tenant_id"]}).sort("created_at", -1).to_list(100)
    return [serialize_doc(d) for d in docs]


@router.post("/docs", status_code=201)
async def create_doc(doc_in: KBDocCreate, db=Depends(get_db), current_user=Depends(get_current_user)):
    """Create a KB document (FAQ, product info, policy, call script)."""
    doc = {
        "tenant_id": current_user["tenant_id"],
        "title": doc_in.title,
        "content": doc_in.content,
        "doc_type": doc_in.doc_type,
        "file_url": None,
        "created_by": current_user["_id"],
        "created_at": datetime.utcnow(),
    }
    result = await db.knowledge_base_docs.insert_one(doc)
    doc["_id"] = result.inserted_id

    # Index for RAG
    await index_document(db, str(result.inserted_id), doc_in.content, current_user["tenant_id"])

    return serialize_doc(doc)


@router.post("/upload", status_code=201)
async def upload_pdf(
    title: str = Form(...),
    doc_type: str = Form("product"),
    file: UploadFile = File(...),
    db=Depends(get_db),
    current_user=Depends(get_current_user),
):
    """Upload a PDF, extract text, and index it for RAG."""
    if not file.filename.endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files supported")

    content = ""
    try:
        import fitz  # PyMuPDF
        pdf_bytes = await file.read()
        pdf_doc = fitz.open(stream=pdf_bytes, filetype="pdf")
        for page in pdf_doc:
            content += page.get_text()
        pdf_doc.close()
    except ImportError:
        # If PyMuPDF not installed, store placeholder
        content = f"[PDF content from: {file.filename}]"

    doc = {
        "tenant_id": current_user["tenant_id"],
        "title": title,
        "content": content[:50000],  # cap at 50k chars
        "doc_type": doc_type,
        "file_url": file.filename,
        "created_by": current_user["_id"],
        "created_at": datetime.utcnow(),
    }
    result = await db.knowledge_base_docs.insert_one(doc)
    doc["_id"] = result.inserted_id

    chunk_count = await index_document(db, str(result.inserted_id), content, current_user["tenant_id"])

    return {**serialize_doc(doc), "chunks_indexed": chunk_count}


@router.post("/scrape", status_code=201)
async def scrape_website(
    title: str = Form(...),
    url: str = Form(...),
    doc_type: str = Form("website"),
    db=Depends(get_db),
    current_user=Depends(get_current_user),
):
    """Scrape a website URL and index it for RAG."""
    content = await scrape_url(url)
    if not content:
        raise HTTPException(status_code=400, detail="Failed to scrape content from URL")

    doc = {
        "tenant_id": current_user["tenant_id"],
        "title": title,
        "content": content[:50000],
        "doc_type": doc_type,
        "file_url": url,
        "created_by": current_user["_id"],
        "created_at": datetime.utcnow(),
    }
    result = await db.knowledge_base_docs.insert_one(doc)
    doc["_id"] = result.inserted_id

    chunk_count = await index_document(db, str(result.inserted_id), content, current_user["tenant_id"])

    return {**serialize_doc(doc), "chunks_indexed": chunk_count}


@router.post("/search")
async def semantic_search(req: KBSearchRequest, db=Depends(get_db), current_user=Depends(get_current_user)):
    """Semantic similarity search over the knowledge base."""
    results = await similarity_search(db, req.query, current_user["tenant_id"], req.top_k)
    return {"query": req.query, "results": results}


@router.delete("/docs/{doc_id}", status_code=204)
async def delete_doc(doc_id: str, db=Depends(get_db), current_user=Depends(get_current_user)):
    """Delete a KB document and its embeddings."""
    result = await db.knowledge_base_docs.delete_one({"_id": ObjectId(doc_id), "tenant_id": current_user["tenant_id"]})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Document not found")
    await db.embeddings.delete_many({"doc_id": ObjectId(doc_id)})
