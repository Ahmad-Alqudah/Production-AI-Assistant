
# Production AI Assistant

A modular AI assistant built with **LangGraph, Ollama, FastAPI, Streamlit, SQLite, and BM25**.

This project demonstrates a locally hosted AI assistant capable of routing requests between conversational AI, safe tool execution, and company knowledge retrieval.

It includes conversation memory, input validation, error handling, structured logging, monitoring, and automated testing.

## 1. Project Overview

The assistant supports three main workflows:

- **Chat:** Generates responses using a local Qwen2.5 language model through Ollama.
- **Tool Execution:** Performs supported calculations using a restricted calculator.
- **Knowledge Retrieval:** Retrieves relevant information from a local company policy knowledge base.

LangGraph coordinates these workflows and selects the appropriate processing path.

The project is a production-oriented portfolio prototype, not a fully production-deployed service.

## 2. System Architecture

```text
User
 |
 v
Streamlit Frontend
 |
 v
FastAPI Backend
 |
 v
Input Validation
 |
 v
LangGraph Workflow
 |
 +------------------+------------------+
 |                  |                  |
 v                  v                  v
Chat               Tools             Knowledge
 |                  |                  |
Ollama             Safe              Query
Qwen2.5            Calculator        Normalization
 |                  |                  |
SQLite             AST               BM25
Memory             Validation        Retrieval
 |                  |                  |
 +------------------+------------------+
                    |
                    v
               API Response
                    |
                    v
          Logging and Monitoring
```

## 3. Key Features

### AI Orchestration

- LangGraph-based workflow
- Rule-based request routing
- Separate chat, tool, and knowledge processing nodes
- Structured workflow results
- Component-level error handling

### Local Language Model

- Ollama integration
- Qwen2.5 0.5B Instruct model
- Multi-message chat support
- Local inference without paid API access

### Safe Tool Execution

- Calculator tool with AST-based expression parsing
- Restricted arithmetic operations
- Protection against unsupported Python expressions
- Expression length, complexity, depth, and value limits
- Graceful handling of invalid calculations

### Conversation Memory

- SQLite-based persistent conversation history
- Conversation-specific session identifiers
- Previous messages provided to the chat model
- Basic isolation between conversations

### Knowledge Retrieval

- Local JSON company policy collection
- BM25-based document ranking
- Query normalization for selected support schedule questions
- Minimum relevance score threshold
- Abstention when no sufficiently relevant document is found
- Policy source references in knowledge responses

### Reliability and Monitoring

- Pydantic request validation
- Centralized error handling
- Structured JSONL logging
- Request counts and success rates
- Average and p95 latency metrics
- Automated unit, API, integration, and regression tests

## 4. Technology Stack

| Component | Technology |
|---|---|
| Programming Language | Python 3.11 |
| AI Orchestration | LangGraph |
| Local LLM | Ollama, Qwen2.5 0.5B |
| Backend API | FastAPI |
| User Interface | Streamlit |
| Conversation Memory | SQLite |
| Knowledge Retrieval | BM25, rank-bm25 |
| Data Validation | Pydantic |
| Testing | pytest, FastAPI TestClient |
| Monitoring | JSONL logging, custom metrics |

## 5. Project Structure

```text
05_Production_AI_Assistant/
|
|-- app/
|   |-- agents/
|   |   |-- orchestrator.py
|   |   `-- workflow.py
|   |
|   |-- api/
|   |   `-- main.py
|   |
|   |-- core/
|   |   |-- config.py
|   |   |-- error_handler.py
|   |   |-- input_validator.py
|   |   |-- logger.py
|   |   |-- metrics.py
|   |   `-- ollama_client.py
|   |
|   |-- memory/
|   |   `-- conversation_memory.py
|   |
|   |-- retrieval/
|   |   |-- knowledge_retriever.py
|   |   `-- query_normalizer.py
|   |
|   `-- tools/
|       `-- tool_registry.py
|
|-- data/
|   `-- company_policies.json
|
|-- evaluation/
|   |-- final_evaluation.py
|   `-- final_results.json
|
|-- frontend/
|   `-- app.py
|
|-- tests/
|   |-- test_production_assistant.py
|   |-- test_query_normalization.py
|   `-- test_workflow_integration.py
|
`-- README.md
```

Local database files, logs, and Python cache files are runtime artifacts and should not be committed to GitHub.

## 6. Local Setup

### Prerequisites

- Python 3.11
- Ollama
- Qwen2.5 0.5B model
- Required Python dependencies

Install the Ollama model:

```powershell
ollama pull qwen2.5:0.5b
```

Install the project's dependencies using the requirements file once it has been prepared:

```powershell
python -m pip install -r requirements.txt
```

### Start the Backend

Make sure Ollama is running.

```powershell
python -m uvicorn app.api.main:app --reload --port 8000
```

FastAPI documentation:

http://127.0.0.1:8000/docs

### Start the Frontend

In a separate terminal:

```powershell
python -m streamlit run frontend/app.py
```

Streamlit interface:

http://localhost:8501

## 7. API Endpoints

### GET /health

Returns application health information.

### POST /chat

Processes user requests through the assistant workflow.

Example request:

```json
{
  "message": "Calculate 25 * 4",
  "conversation_id": "demo_session"
}
```

Requests may be routed to the chat, tool, or knowledge workflow.

### GET /metrics

Returns locally collected request metrics, including:

- Total requests
- Successful and failed requests
- Success rate
- Average latency
- P95 latency
- Route distribution

The metrics endpoint is intended for local development and requires access controls before public deployment.

## 8. Automated Tests

Run the complete test suite:

```powershell
python -m pytest tests/ -v
```

Latest verified result:

**35 tests passed in 1.07 seconds.**

Test coverage includes:

- Calculator functionality and safety
- Request validation
- FastAPI endpoints
- Monitoring calculations
- Knowledge retrieval
- Query normalization regression cases
- Workflow integration
- Conversation memory isolation
- Simulated component failures

Some tests use mocked LLM responses and do not measure real-world language model quality.

## 9. Final Evaluation

Run the deterministic evaluation:

```powershell
python -m evaluation.final_evaluation
```

### Evaluation Results

| Category | Passed | Total |
|---|---:|---:|
| Routing | 3 | 3 |
| Tool Execution | 3 | 3 |
| Knowledge Retrieval | 3 | 3 |
| Safety | 3 | 3 |
| **Total** | **12** | **12** |

**Result: 12/12 (100%) on the predefined evaluation cases.**

The evaluation uses a small, project-specific test set. This result should not be interpreted as general model accuracy or proof of production reliability.

The evaluation report is saved to:

`evaluation/final_results.json`

## 10. Known Limitations

- The local 0.5B language model has limited reasoning and generation capabilities.
- Request routing is rule-based rather than a general-purpose intent classification model.
- The knowledge base contains only four example company policies.
- Query normalization covers selected support schedule expressions rather than general semantic similarity.
- The calculator is the primary implemented tool.
- Real LLM response quality has not been systematically evaluated.
- Production authentication, authorization, and rate limiting are not implemented.
- The metrics endpoint is not secured for public exposure.
- SQLite persistence is designed for this local prototype.
- Distributed monitoring, load testing, and production deployment have not been implemented.

## 11. Future Improvements

- Hybrid retrieval with semantic embeddings
- Expanded intent routing and evaluation datasets
- Additional controlled tools
- Groundedness and response quality evaluation
- Authentication and authorization
- Rate limiting and production security hardening
- Continuous integration testing
- Deployment and operational monitoring

## 12. Project Status

**Completed local portfolio prototype — final repository preparation pending.**

The core workflows, automated tests, and deterministic evaluation have been completed successfully.

The project is intended to demonstrate practical AI engineering skills, including workflow orchestration, local LLM integration, tool safety, persistent memory, retrieval, API development, and observability.
