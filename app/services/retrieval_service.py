import re
from typing import Any, Dict, List, Optional
from app.config import settings
from app.repositories.kb_repository import KBChunk, KBRepository


class RetrievalService:

    def __init__(self, kb_repo: Optional[KBRepository] = None):
        self.kb_repo = kb_repo or KBRepository()
        self._chunks: List[KBChunk] = self.kb_repo.get_all_chunks()
        self._vectorizer = None
        self._tfidf_matrix = None
        self._init_index()

    def _init_index(self) -> None:
        if not self._chunks:
            return

        try:
            from sklearn.feature_extraction.text import TfidfVectorizer

            corpus = [c.full_text for c in self._chunks]
            self._vectorizer = TfidfVectorizer(
                stop_words="english", ngram_range=(1, 2)
            )
            self._tfidf_matrix = self._vectorizer.fit_transform(corpus)
        except Exception:
            self._vectorizer = None
            self._tfidf_matrix = None

    def retrieve(
        self,
        query: str,
        top_k: Optional[int] = None,
        min_score: float = 0.05,
    ) -> List[Dict[str, Any]]:
        if not query or not self._chunks:
            return []

        k = top_k if top_k is not None else settings.top_k

        if self._vectorizer is not None and self._tfidf_matrix is not None:
            try:
                from sklearn.metrics.pairwise import cosine_similarity

                q_vec = self._vectorizer.transform([query])
                scores = cosine_similarity(q_vec, self._tfidf_matrix)[0]

                results = []
                for idx, score in enumerate(scores):
                    if score >= min_score:
                        chunk = self._chunks[idx]
                        results.append(
                            {
                                "chunk_id": chunk.chunk_id,
                                "title": chunk.doc_title,
                                "path": chunk.relative_path,
                                "heading": chunk.heading,
                                "content": chunk.content,
                                "relevance_score": float(round(score, 4)),
                            }
                        )

                results.sort(key=lambda x: x["relevance_score"], reverse=True)
                return results[:k]
            except Exception:
                pass

        # Fallback keyword overlap scoring if tfidf fails
        return self._keyword_retrieve(query, k, min_score)

    def _keyword_retrieve(
        self, query: str, top_k: int, min_score: float
    ) -> List[Dict[str, Any]]:
        query_words = set(re.findall(r"\w+", query.lower()))
        if not query_words:
            return []

        results = []
        for chunk in self._chunks:
            chunk_words = set(re.findall(r"\w+", chunk.full_text.lower()))
            overlap = query_words.intersection(chunk_words)
            score = len(overlap) / max(len(query_words), 1)

            if score >= min_score:
                results.append(
                    {
                        "chunk_id": chunk.chunk_id,
                        "title": chunk.doc_title,
                        "path": chunk.relative_path,
                        "heading": chunk.heading,
                        "content": chunk.content,
                        "relevance_score": float(round(score, 4)),
                    }
                )

        results.sort(key=lambda x: x["relevance_score"], reverse=True)
        return results[:top_k]
