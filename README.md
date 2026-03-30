# JD-Aware Agentic Resume Builder

Portfolio-ready starter project for a resume optimization system that tailors a resume against a target job description using a LangGraph workflow, retrieval-backed evidence, and MCP-style service boundaries.

## Why this project is strong

This project is not a generic "resume rewriter." It is designed around three interview-friendly ideas:

1. `LangGraph` orchestrates a stateful, branch-aware workflow instead of a single prompt.
2. `RAG` grounds rewrites in a career knowledge base so the system does not invent claims.
3. `MCP` provides a clean boundary for external tools like document parsing, validation, scoring, and export.

## Current status

The repository now includes:

- a FastAPI backend entrypoint
- a Streamlit demo UI
- typed schemas for resume, JD, evidence, and rewrite plans
- a LangGraph workflow skeleton with real nodes and conditional routing
- deterministic placeholder implementations for parsing, scoring, retrieval, rewriting, validation, diffing, and export
- MCP server contracts documented as separate modules

The graph runs end-to-end, but the parsing, retrieval, and rewrite logic is intentionally lightweight so you can replace each part with better LLM, vector, and MCP-backed implementations.

If `langgraph` is not installed yet, the project falls back to a sequential executor with the same node order so the starter app can still run locally.

## Architecture

### Layers

- `ui/`: frontend for pasting a resume, JD, and optional profile notes
- `app/graph/`: LangGraph state, nodes, routing, and execution
- `app/services/`: parsing, scoring, diffing, and export helpers
- `app/retrieval/`: retrieval interfaces and a starter lexical retriever
- `mcp_servers/`: contracts for document processing, JD analysis, validation, export, and career KB access
- `data/`: local storage for uploaded resumes, profiles, JDs, and export output

### Workflow

`START -> ingest_inputs -> parse_resume -> parse_jd -> score_current_resume -> gap_analysis -> retrieve_supporting_evidence -> evidence_sufficiency_check -> build_rewrite_plan -> rewrite_resume_sections -> claim_validation -> ats_rescore -> diff_generator -> human_review_gate -> export_resume -> END`

Conditional branches are implemented for:

- insufficient evidence
- failed claim validation with retry
- human review before export

## Quickstart

### 1. Install dependencies

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
```

### 2. Run the API

```bash
uvicorn app.main:app --reload
```

### 3. Run the demo UI

```bash
streamlit run ui/streamlit_app.py
```

## Example API payload

```json
{
  "resume_text": "SUMMARY\nData analyst with Python and SQL...\n\nEXPERIENCE\nTresVista | Data Analyst\n- Built dashboards for clients",
  "jd_text": "We are hiring a Data Analyst with SQL, Python, dashboarding, and stakeholder communication experience.",
  "master_profile_docs": [
    "Built Tableau dashboards for portfolio reporting and automated recurring SQL data pulls for weekly reviews."
  ],
  "rewrite_mode": "balanced",
  "manual_review": false
}
```

## What to upgrade next

### MVP upgrades

- replace lexical parsing with LLM-structured extraction
- replace lexical retrieval with Chroma or FAISS
- plug in a real ATS scorer
- improve export formatting with resume templates

### Agentic upgrades

- add a user clarification branch when evidence is insufficient
- persist version history and diff acceptance decisions
- add human approval checkpoints in the UI
- track before/after alignment metrics in a database

### MCP upgrades

- implement `mcp_servers/doc_processing_server` for PDF and DOCX parsing
- implement `mcp_servers/career_kb_server` for evidence retrieval over your personal knowledge base
- implement `mcp_servers/validator_server` for claim checking and ATS scoring
- implement `mcp_servers/export_server` for DOCX and PDF rendering

## Interview summary

You can describe the system like this:

> Built a JD-aware resume optimization agent using LangGraph for stateful orchestration, retrieval over a career knowledge base for evidence-backed rewriting, and MCP-style tool boundaries for parsing, validation, scoring, and export. The workflow parses the resume and job description, identifies alignment gaps, retrieves supporting evidence, rewrites only supported sections, validates claims, and produces before/after diffs with exportable outputs.
