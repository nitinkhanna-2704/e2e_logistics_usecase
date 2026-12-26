## Phase 1 — Foundations
### Weeks 1–2

### Week 1: Architecture and infrastructure
- Define business requirements and user stories.
- Design architecture and sequence diagrams.
- Create architecture decision records (ADRs).
- Set up Git, Python project structure, Docker and Floci.
- Configure persistent Floci state.
Deliverable: Architecture document, repo structure and running development environment.
## Phase 2 — Knowledge and data
### Weeks 3–4

### Week 2: Azure document ingestion
- Blob Storage using Python Azure SDK.
- Upload SOP Markdown, PDF and DOCX documents.
- Build document parsing, chunking and metadata extraction.
- Trigger ingestion through Event Grid and Service Bus.
- Implement retries and dead-letter handling.
### Week 3: Enterprise RAG
- Create Azure AI Search indexes.
- Generate embeddings using Ollama.
- Store vectors and metadata.
- Implement hybrid retrieval and filters.
- Add reranking and citations.
- Compare retrieval quality using Recall@K, MRR and nDCG.
Deliverable: An ingestion pipeline and searchable enterprise knowledge base.
## Phase 3 — Agent engineering
### Weeks 5–6

### Week 4: LangGraph and agentic workflows
- Build a supervisor/router graph.
- Implement RAG, SQL and operational tools.
- Add human approval for sensitive actions.
- Implement tool error recovery and retries.
- Add structured outputs and tool validation.
### Week 5: Memory and context engineering
- Working memory and graph state.
- PostgreSQL-backed conversation checkpoints.
- Long-term user memory.
- Conversation summarisation.
- Context window and token budget management.
- Memory retrieval and deletion controls.
Deliverable: Multi-turn agent with persistent memory and controlled tool execution.
## Phase 4 — Application and security
### Weeks 7–8

### Week 6: FastAPI application
- REST APIs and streaming responses.
- Authentication middleware.
- Request validation and exception handling.
- Async database and LLM calls.
- User and tenant-level isolation.
### Week 7: Azure security and deployment
- Entra ID authentication.
- Managed Identity.
- Key Vault integration.
- Docker multi-stage builds.
- Container Registry.
- Container Apps deployment.
- Network and API gateway concepts.
Deliverable: Containerised, authenticated application with secrets managed separately.
## Phase 5 — Production engineering
### Weeks 9–10

### Week 8: CI/CD and evaluation
- Azure DevOps pipeline YAML.
- Pytest unit and integration tests.
- RAG evaluation.
- Agent trajectory and tool-use evaluation.
- LLM-as-a-judge evaluation.
- Security and dependency scanning.
- Deployment gates and rollback.
### Week 9: Observability and reliability
- OpenTelemetry instrumentation.
- Azure Monitor and KQL.
- LLM latency and token tracking.
- Retrieval and tool execution traces.
- Rate limits, timeouts and circuit breakers.
- Cost and performance optimisation.
### Week 10: Production simulation
- Simulate multiple concurrent users.
- Load and stress testing.
- Failure and recovery testing.
- Security testing.
- Deploy to real Azure where needed.
- Prepare system design and FDE case-study presentation.
Deliverable: An end-to-end enterprise AI application and technical portfolio.