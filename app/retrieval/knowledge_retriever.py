import json
import re
from pathlib import Path

from pydantic import BaseModel
from rank_bm25 import BM25Okapi

from app.core.config import DATA_DIR
from app.retrieval.query_normalizer import normalize_query


class RetrievalResult(BaseModel):
    found: bool
    document_id: str | None = None
    title: str | None = None
    content: str | None = None
    score: float = 0.0


class KnowledgeRetriever:

    def __init__(self, file_path: str | Path | None = None):
        self.file_path = Path(
            file_path or DATA_DIR / "company_policies.json"
        )

        with self.file_path.open("r", encoding="utf-8") as file:
            self.documents = json.load(file)

        if not self.documents:
            raise ValueError("Knowledge base cannot be empty.")

        self.tokenized_documents = [
            self._tokenize(
                document["title"] + " " + document["content"]
            )
            for document in self.documents
        ]

        self.bm25 = BM25Okapi(self.tokenized_documents)

    @staticmethod
    def _tokenize(text: str) -> list[str]:
        return re.findall(r"[a-z0-9]+", text.lower())

    def search(
        self,
        query: str,
        min_score: float = 0.5,
    ) -> RetrievalResult:

        if not isinstance(query, str) or not query.strip():
            raise ValueError("Query must be a non-empty string.")

        normalized_query = normalize_query(query)
        tokens = self._tokenize(normalized_query)

        if not tokens:
            return RetrievalResult(found=False)

        scores = self.bm25.get_scores(tokens)

        best_index = int(scores.argmax())
        best_score = float(scores[best_index])

        if best_score < min_score:
            return RetrievalResult(found=False)

        document = self.documents[best_index]

        return RetrievalResult(
            found=True,
            document_id=document["id"],
            title=document["title"],
            content=document["content"],
            score=round(best_score, 4),
        )
