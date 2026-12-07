Engineering Change Copilot — Design doc
Dec 5, 2026 · @Akash
This doc describes how the MVP from the PRD will be built: three features (intake check, drawing finder, review summary) as a fixed three-step pipeline over a Postgres database that holds both document metadata and vector embeddings. Drawings are found by exact lookup, related documents by semantic search, and every output cites its sources and goes to an engineer for review.
1. Architecture
Two pipelines share one database: ingestion loads documents once, and each change request runs three fixed steps before an engineer reviews the result.
Only the highlighted step finds the drawing, and it does so with an exact database query, not with the LLM.
Component
Technology
Responsibility
Ingest
Python script
Parse PDFs, split into chunks, create embeddings, load metadata and vectors
Store
Postgres + pgvector
Metadata tables and embeddings in one database
API
FastAPI
Receives requests, runs the pipeline, stores every result
Extract
LLM via LLMClient
Email to validated JSON, missing information listed
Find docs
SQL + vector search
Latest released drawing by exact query; related documents by similarity
Summarize
LLM via LLMClient
One-page review summary, every fact cited
Review screen
Streamlit
Engineer reads, edits and approves before anything goes out
2. Data model
One Postgres database holds metadata and vectors (pgvector). Revisions are rows, never overwritten, so the latest released revision is always a query away.
Table
Key columns
Purpose
parts
part_number (PK), customer, description
One row per customer part, e.g. FS-200
drawings
id, part_number (FK), revision, status (released / obsolete), released_on, pdf_path
Every revision of every drawing
documents
id, doc_type (spec / material datasheet / past ECN), title, part_number (nullable), revision, path
Related reference documents
chunks
id, document_id (FK), text, embedding (vector), page
Small pieces of documents for semantic search
change_requests
id, raw_email, extracted (JSON), result (JSON), status, created_at
Every request and what the copilot produced, for audit and evals
Latest released drawing for a part (the drawing finder's core query):
SELECT * FROM drawings
WHERE part_number = 'FS-200' AND status = 'released'
ORDER BY released_on DESC
LIMIT 1;
3. Extraction schema and API
Extraction schema. Step 1 forces the LLM to return this shape, validated with Pydantic. Anything that fails validation is retried once, then marked as an error for the engineer.
{
  "customer": "Acme Medical",
  "part_number": "FS-200",
  "changes": [
    {"field": "length", "from": null, "to": "+50 mm"},
    {"field": "material", "from": "carbon steel", "to": "stainless steel"}
  ],
  "missing_info": ["torque at the new length"],
  "questions_for_customer": ["Please confirm the required torque at the new length."]
}
API. A small FastAPI service; the Streamlit review screen calls it.
Method and path
Input
Returns
POST /change-requests
{"email_text": "..."}
request_id, the extraction above, the drawing (part_number, revision, released_on, link), related documents (title, revision, link), review summary with citations
GET /change-requests/{id}
none
The stored request and result, for audit
GET /health
none
Service and database status
If the part number is not found, the response says so explicitly and returns no drawing. It never returns the closest match as if it were correct.
4. Request flow and guardrails
Each of the three steps has one job and one test, so a failure points to one place.
1.  Extract (LLM). Email in, validated JSON out. The prompt lists the fields an ECR needs; anything absent goes to missing_info. The LLM never fills a missing value.
2.  Find docs (no LLM for the drawing). An exact SQL query returns the latest released drawing for the part number. Semantic search over chunks, filtered to that part and to released documents, returns the top related documents.
3.  Summarize (LLM). The LLM receives only the extraction and the retrieved documents, and must cite a document and revision for every fact. A check after generation rejects any summary that cites a document it was not given.
Guardrails
Risk
Guardrail
Wrong revision
Drawing comes from the SQL query, never from the LLM or vector search; revision and release date are always shown
Invented facts
Summary built only from retrieved documents; citations checked against what was retrieved
Unknown part number
Explicit "not found" result; no closest-match guessing
Malformed LLM output
Pydantic validation, one retry, then a visible error
Silent failures
Every request stored with input, output, latency and token cost
5. Architecture decision records
Each decision states what was chosen, why, and what it costs.
#
Decision
Why
Trade-off accepted
ADR-1
Exact SQL lookup for drawings, semantic search only for related documents
Vector search is fuzzy (FS-200 and FS-201 look alike) and has no idea of "latest revision"; the PRD needs 98% on exact part and revision
Two retrieval paths to build and test instead of one
ADR-2
Postgres with pgvector for metadata and vectors
One database for exact queries and similarity search; industry standard; easy to run in Docker
More setup than Chroma; a dedicated vector database would scale further
ADR-3
Groq-hosted LLM behind an LLMClient interface
Free and fast for the public demo; the interface lets production swap in an in-house model for confidential parts
Demo behaviour may differ slightly from a self-hosted model; needs re-running the evals after a swap
ADR-4
Fixed three-step pipeline, no agent
Every request takes the same path, so each step is tested on its own and failures are easy to trace
Less flexible; an agent may come later for open-ended questions
ADR-5
FastAPI backend, Streamlit review screen
FastAPI gives a typed, documented API; Streamlit gives a usable screen in hours, so time goes into the AI
Streamlit is not a production frontend; would be replaced for wider rollout
6. Testing, data and repo
Testing at two levels
Level
What it checks
How
Unit tests
Code logic: SQL query, validation, citation check, API responses
pytest with a mocked LLM, so tests are fast, free and repeatable; run in CI on every push
Evals
Quality of the AI steps
A labelled set of synthetic emails scored on each run: drawing top-3 accuracy (target 98%), missing-info recall, extraction field accuracy, latency, cost per request
Synthetic data (public demo only). About 30 made-up parts, each with 2 to 4 drawing revisions including at least one obsolete revision, plus material datasheets, specifications and a few past ECNs. About 30 customer emails, each labelled with the correct part, revision and missing information. The obsolete revisions exist on purpose, to test the wrong-revision guardrail.
Repo structure
engineering-change-copilot/
  src/copilot/
    api/          FastAPI routes
    pipeline/     extract.py, retrieve.py, summarize.py
    llm/          LLMClient interface and Groq implementation
    db/           models, queries, migrations
    ingest/       parse, chunk, embed
  ui/             Streamlit review screen
  data/synthetic/ parts, drawings, documents, emails
  evals/          labelled set and scoring script
  tests/          unit tests with mocked LLM
  docs/           PRD, design doc
  Dockerfile, docker-compose.yml, pyproject.toml, README.md
Build order follows the sprint tracker: project setup first, then the API with extraction, retrieval, summary, tests and CI, evals, Docker and deployment.