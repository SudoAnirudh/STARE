from app.repositories.kb_repository import KBRepository
from app.services.retrieval_service import RetrievalService


def test_kb_repository_loading():
    kb_repo = KBRepository()
    chunks = kb_repo.get_all_chunks()
    assert len(chunks) > 0, "KB repository should load markdown section chunks"
    first = chunks[0]
    assert first.doc_title is not None
    assert first.relative_path is not None


def test_retrieval_service_query():
    retrieval_service = RetrievalService()
    results = retrieval_service.retrieve("ERR_CONNECTION_TIMEOUT DataBridge Pro", top_k=3)
    assert len(results) > 0
    top = results[0]
    assert "databridge" in top["path"].lower() or "timeout" in top["content"].lower()
    assert top["relevance_score"] > 0.0
