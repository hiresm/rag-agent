# Architecture & Design Overview

This document provides a **high-level overview** of the platform architecture. For detailed specifications, refer to the specialized documentation files linked throughout this document.

## Documentation Structure

This architecture is documented across multiple specialized files for easier navigation and maintenance:

### Core Architecture

- **[Design.md](./Design.md)** (this file) - High-level overview and system architecture

### Project structure

```text
rag/
├─ AGENTS.md
├─ agents/
│  └─ product-agent/
├─ data/
│  ├─ sample-data/
│  └─ scripts/
├─ deploy/
│  ├─ local/
│  └─ prod/
├─ docs/
│  ├─ Design.md
│  └─ ImplementationLog.md
└─ frontend/
```



## Table of Contents

- 1. Purpose and Vision
- 2. Core Architectural Principles
- 3. System Components
- 4. Key Features
- 5. Technology Stack

## 1. Purpose and Vision

This application provides customers with the ability to easily search for products.

**Core Capabilities:**

- Product search with semantic understanding in catalog
- Multimodal retrieval (semantic and keyword)
- Tool integration (MCP servers, web search, internal APIs)

**Key Non-Functional Capabilities:**

- Reproducibility (deterministic data pipeline)
- Security (user data isolation)

## 2. Core Architectural Principles

- **Backend**: FastAPI, RAG
- **Frontend**: TBD
- **Data Layer**: Qdrant vector database
- **Local Deployment**: Docker Compose
- **Production Deployment**: Azure, Terraform

## 3. System Components

### 3.1 Backend

- Endpoints: `/chat`, `/threads`
- Orchestrates: RAG, semantic cache

### 3.2 Frontend

- TBD

### 3.3 Data Layer

- Embeddings, full-text search

### 3.4 Authentication and Authorization

- TBD

### 3.5 Observability

- Lnagfuse

## 4. Key Features

### 4.1 Retrieval and Search

- **Simple RAG**: Vector similarity with prompt injecton
- **Hybrid Retrieval**: Semantic and keyword search, RRF fusion

### 4.1 Personalization and memory

- **Conversation Storage**: Raw transcript of threads
- **User Profiles**: Structured personalozation
- **Semantic memory**: Vector search over conversation summaries

## 5. Technology Stack

### 5.1 Core Technologies

- **Backend**: Python 3.14+, FastAPI, Pydantic
- **Frontend**: TBD
- **Database**: Qdrant
- **LLM**: Azure OpenAI (GPT-5+)
- **Embeddings**: text-embedding-3-small

### 5.2 Key Libraries and Frameworks

- **Observability**: Langfuse
- **Deployment**: Docker, Terraform

### 5.3 Testing strategy

- **Unit tests**: pytest for business logic
- **Integration tests**: databse
