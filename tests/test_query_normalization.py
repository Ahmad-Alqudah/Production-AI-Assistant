import pytest

from app.retrieval.knowledge_retriever import KnowledgeRetriever
from app.retrieval.query_normalizer import normalize_query


@pytest.fixture
def retriever():
    return KnowledgeRetriever()


@pytest.mark.parametrize(
    "question",
    [
        "What is the company policy for support hours?",
        "What are the customer support working hours?",
        "When is customer support available?",
    ],
)
def test_support_schedule_retrieval(retriever, question):
    result = retriever.search(question)

    assert result.found is True
    assert result.document_id == "POL-003"
    assert result.score >= 0.5


def test_refund_policy_unchanged(retriever):
    result = retriever.search(
        "What is the company policy for refunds?"
    )

    assert result.found is True
    assert result.document_id == "POL-001"


def test_unrelated_question_rejected(retriever):
    result = retriever.search(
        "According to the company policy, can I travel to Mars?"
    )

    assert result.found is False


def test_normalizer_does_not_change_unrelated_query():
    question = "What is the company policy for refunds?"

    assert normalize_query(question) == question
