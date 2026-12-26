# Project
e2e-logistics is a complete end-to-end AI system for cold-chain fleet management that enables stakeholders to "chat with their data" regarding temperature anomalies, route disruptions, and operational playbooks. The system integrates:

- LLM-powered agent using LangGraph with Ollama local LLMs
- FAISS vector store for SOP document retrieval-augmented generation (RAG)
- MySQL database with fleet telemetry views (FDE_VIEWS.VW_ACTIVE_FLEET)
- Audit logging system for agent actions (FDE_VIEWS.AgentAuditLog)
- Streamlit dashboard for dispatch console operations


# Repository Structure
```
e2e_logistics/
├── .gitignore              # Ignores __pycache__, .fde_venv, .env 
├── .env                    # Environment variables (DB creds, LLM configs)
├── requirements.txt        # Python dependencies
├── README.md               # You are here
├── migrate.py              # Database migration script
├── src/                    # Source code
│   ├── agent_tools.py      # SQL query, SOP search, weather tools
│   ├── orchestrator.py     # LangGraph state machine agent
│   ├── ui.py               # Streamlit dispatch console UI
│   ├── ingest_sop_faiss.py # SOP ingestion & FAISS indexing
│   └── prompts/
│       └── system_prompt.txt  # Agent system instructions
├── data/                   # Input data
│   ├── policy/            # SOP documents
│   └── dynamic_supply_chain_logistics_dataset.csv
├── output/                 # Generated outputs
│   └── faiss_index/       # Vector store index
├── notes/                  # Project notes
│   └── floci-setup.md     # Azure MySQL Floci setup guide
└── .fde_venv/             # Virtual environment
```

## Key Features
1. Cold-Chain Dispatch Console (ui.py)
Multi-tab interface with three modes:
Dispatch Console: Real-time fleet telemetry queries
Questions to Try: Guided prompt catalog
Security & Audit Logs: View agent execution traces
Built-in question catalog for common fleet inquiries
Real-time audit trail visualization
2. AI Agent Orchestration (orchestrator.py)
LangGraph state machine with tool use
Three core tools:
query_telemetry_data: MySQL FDE_VIEWS.VW_ACTIVE_FLEET queries
fetch_corridor_condition: Weather API integration
search_compliance_sop: FAISS-based SOP retrieval
System prompt enforces cold-chain scope and refusal logic
3. SOP Ingestion & RAG (ingest_sop_faiss.py)
PDF text extraction using PyPDFLoader
Recursive character text splitting (chunk_size=150, overlap=20)
Ollama embeddings for vectorization
FAISS index storage and retrieval
Cached ingestion using hash-based cache
4. Database Integration
View: FDE_VIEWS.VW_ACTIVE_FLEET - selects from dbo.TBL_SC_FKEET_HIST_RAW
Audit Log: FDE_VIEWS.AgentAuditLog - tracks agent sessions, nodes, tools, content
Read-only agent user: USR_FDE_RO with limited permissions
Agent credentials: AGENT_SQL_USER / AGENT_SQL_PASSWORD
5. Environment Configuration (.env)

# Database
SQL_SERVER_HOST=127.0.0.1
SQL_SERVER_PORT=49684
SQL_SERVER_USER=mysqladmin
SQL_SERVER_PASSWORD=Str0ng!Passw0rd
SQL_SERVER_DATABASE=floci

# LLM Configuration
OLLAMA_HOST=http://localhost:11434
OLLAMA_MODEL=nemotron-3-nano:4b
EMBEDDINGS_MODEL=nomic-embed-text

# Paths
SOP_DOCUMENT_PATH=data\policy\Cold_Chain_Incident_SOP_v2.md
FAISS_INDEX_PATH=output\faiss_index

# Agent SQL User
AGENT_SQL_USER='USR_FDE_RO'
AGENT_SQL_PASSWORD='AgentPassword2026!'
Development Phases
This project follows a phased AI agent development roadmap:

## Phase	Focus
phase0-infra	Docker‑Compose infrastructure (OLLAMA, Qdrant, MinIO, PostgreSQL, Keycloak)
phase1-llm-chat	Basic LLM chat endpoint via Ollama
phase2-ingestion	Automated evidence ingestion (SSH/fake files → MinIO)
phase3-vector-store	Chunking, embeddings, Qdrant vector store
phase4-rule-engine	OPA policy evaluation integrated into agent
phase5-agent-orchestration	LangGraph state‑machine agent with retrieval & scoring
phase6-ticket-integration	JIRA/ServiceNow ticket creation on findings
phase7-reporting	PDF/HTML report generation with Jinja2 & WeasyPrint
phase8-observability	OpenTelemetry metrics, Prometheus, Grafana dashboards

### Prerequisites
Python 3.10+ recommended
Ollama installed and running locally (ollama serve)
MySQL 8.0+ database with FDE_VIEWS schema
Streamlit installed: pip install streamlit


### Installation
- Clone the repository:
```code git clone <repo-url>```
- cd e2e_logistics
- Install dependencies:
```code pip install -r requirements.txt```
- Configure environment:
- Copy .env.example to .env (or rename .env if missing)
- Update database credentials and LLM settings
- Initialize SOP ingestion (first-time setup):
```code python src/ingest_sop_faiss.py```
This will:
1. Load data/policy/Cold_Chain_Incident_SOP_v2.md
2. Split into chunks
3. Generate Ollama embeddings
4. Save FAISS index to output/faiss_index/

- Start the Streamlit dashboard:
``` streamlit run src/ui.py```

The app will open at http://localhost:8501 with auto-reload enabled.

### Database Setup
Ensure your MySQL instance has:

Schema FDE_VIEWS created
View VW_ACTIVE_FLEET pointing to base table TBL_SC_FKEET_HIST_RAW
Audit Log table AgentAuditLog with columns:
SessionID BIGINT
NodeExecuted TEXT
ToolName TEXT
Content TEXT
User USR_FDE_RO with SELECT permissions on the view
See notes/floci-setup.md for Azure MySQL Floci setup instructions.

Usage Examples
Dispatch Console Queries
Temperature anomalies:

"Which active records currently have a temperature above 4°C?"

### Risk classification:

"Find active fleet records near Los Angeles, around latitude 33.8 and longitude -118.1."

### SOP compliance:

"What temperature range must fresh perishables maintain?"

### Full investigation:

"Find active fleet records near Los Angeles, check the current weather there, and determine whether the temperature violates the fresh-perishables SOP. What should the dispatcher do?"

### Audit Log Access
Navigate to "Security & Audit Logs" tab
Enter admin credentials (.env: SQL_ADMIN_USER / .env: SQL_ADMIN_PASS)
View agent execution traces including:
Session IDs
Graph nodes executed
Tools triggered
Tool inputs/outputs
Security Considerations
Agent Access Control
The system implements principle of least privilege:

### User	Permissions
USR_FDE_RO	SELECT on FDE_VIEWS.VW_ACTIVE_FLEET only
Admin user	Full access to FDE_VIEWS.AgentAuditLog
Agent processes	INSERT to AgentAuditLog only (audit trail)
SOP Document Security
SOP documents stored in data/policy/
Ingestion via ingest_sop_faiss.py creates FAISS index
RAG retrieval only, no document modification
Hash-based cache prevents re-ingestion (cache/ingestion_hash_cache.json)
Audit Trail Integrity
All agent actions logged to AgentAuditLog
Silent failure mode: audit log errors don't break agent execution
Admins can query logs for compliance and debugging
Configuration Options
File Watcher for Streamlit Reload
Streamlit auto-reload is enabled by default. To customize:

# Disable auto-reload
streamlit run src/ui.py --server.runOnSave false

# Use specific file watcher (Windows)
streamlit run src/ui.py --server.fileWatcherType dotnet
LLM Model Configuration
Update .env:

OLLAMA_MODEL: LLM for chat reasoning (default: nemotron-3-nano:4b)
EMBEDDINGS_MODEL: Embedding model for FAISS (default: nomic-embed-text)
Database Port
Default MySQL port is 3306, but this project uses custom port (configure via SQL_SERVER_PORT in .env).

Development & Contributing
Project Phases
This repository is currently at phase 5 (Agent Orchestration). See the README.md in the root for the full phased roadmap.

Adding New Tools
Define tool in src/agent_tools.py with @tool decorator
Add tool to fde_tools list in src/orchestrator.py
Update system prompt in src/prompts/system_prompt.txt if needed
Add UI references in src/ui.py question catalog
Database Migrations
Run python migrate.py to apply any schema changes to the MySQL instance.

Troubleshooting
Common Issues
Ollama not running: Start with ollama serve
FAISS index missing: Run python src/ingest_sop_faiss.py
Database connection failed: Verify .env credentials and MySQL accessibility
Streamlit not reloading: Try --server.fileWatcherType watchdog
SOP search returning empty: Ensure FAISS index exists and embeddings model matches
File Structure Issues
script_dir = Path(__file__).parent points to src/
project_dir = script_dir.parent points to project root
All .env reads use project_dir / ".env"
FAISS path defaults to output/faiss_index
License
This is proprietary enterprise software. See repository for licensing details.

Built with: Streamlit, LangGraph, LangChain, Ollama, FAISS, MySQL

For: Cold-chain logistics dispatch operations and compliance management

Contact: Review project roadmap phases for integration planning.