# ConstructionLens — AI-Powered Data Centre EPC Intelligence Platform 🏗️⚡

**ConstructionLens** is an enterprise-grade AI-powered project control and intelligence platform designed specifically for Data Centre Engineering, Procurement, and Construction (EPC) projects. It unifies document RAG intelligence, clause-by-clause compliance auditing, ESG water stress risk analysis, CPM schedule delay simulation, role-based site photo management, and executive handover readiness into a single cohesive platform.

---

## 🌟 Key Modules & Capabilities

### 1. Role-Based Administration Workspace
Enforces strict server-side Role-Based Access Control (RBAC) across five specialized project roles:
- **Project Director**: Complete administrative control, executive KPIs, deletion privileges, and portfolio oversight.
- **Project Manager**: Daily site progress monitoring, document repository management, and project photo control.
- **Planning Engineer**: Schedule Risk Engine (CPM), critical path simulation, slack variance analysis, and milestone tagging.
- **QA/QC Engineer**: Clause-by-clause specification auditing, QA remarks, NCR management, and inspection photo verification.
- **Commissioning Engineer**: System dependency trees, FAT/SAT test script validation, and handover readiness scoring.

### 2. Knowledge Copilot V2 (RAG & Knowledge Engine)
- **Knowledge Source Router**: Intelligently routes queries across 12 intent categories to the optimal data subsystem without forcing unnecessary vector chunk searches.
- **Persistent Document Catalog & Repository Intelligence**: Zero-retrieval instant metadata lookups, vendor indexes, and repository-level summaries.
- **14-Component RAG Pipeline**: Intent Classification, Query Decomposition, BM25 + Dense Hybrid Search, Context Compressor, Evidence Graph, Grounding Validator, and RAGAS Evaluation.

### 3. Compliance & ESG Water Stress Rule Engine
- **Spec vs. Submittal Audit**: Clause-by-clause non-conformance detection between baseline engineering specifications and contractor proposals.
- **ESG Water Stress Engine**: Automatically flags water-cooled evaporative cooling towers in high/extremely high water stress zones (WRI Aqueduct Index > 4.0) and recommends air-cooled or adiabatic alternatives.

### 4. Predictive Schedule Risk Engine (CPM)
- Critical Path Method (CPM) calculation engine calculating slack, early/late dates, and delay burn rates.
- What-If Scenario Simulator for modeling procurement delays and weather impacts on completion dates.

### 5. Site Photo Management Module
- Role-authorized photo studio featuring multi-file Drag & Drop upload, high-res photo inspection modal, QA/Commissioning remarks, and future AI vision model extension schema (`ai_description`, `detected_equipment`, `detected_defects`, `progress_percentage`, `safety_violations`, `image_embeddings`).

### 6. Enterprise Plans & Pricing Section
- Public marketing landing page extension with transparent tier pricing (Starter, Growth, Enterprise), 13-feature comparison matrix, add-ons grid, FAQ accordion, and interactive consultation request modal (`/pricing`).

---

## 🛠️ Technology Stack

- **Backend**: Python 3.12, FastAPI, Pydantic V2, Pytest, Uvicorn, Starlette.
- **AI & Embeddings**: SentenceTransformers (`BAAI/bge-small-en-v1.5`), Groq LLM API, Rank-BM25, Hybrid Search.
- **Frontend**: React 18, Vite 5, TailwindCSS, Lucide Icons, React Router DOM v6.

---

## 📂 Repository Structure

```text
constructionlens/
├── backend/                        # FastAPI Backend Application
│   ├── app/
│   │   ├── api/v1/routes/          # REST API Endpoints (documents, knowledge, compliance, schedule, photos, etc.)
│   │   ├── core/                   # Security, Request Context, RBAC, Logging, Config
│   │   ├── dependencies/           # FastAPI Dependency Injection Providers
│   │   └── services/               # Business Logic Services (copilot, compliance, schedule, photos, vectorstore)
│   ├── data/                       # Persistent JSON Databases & Storage
│   │   ├── document_catalog.json   # Document Catalog Profiles
│   │   └── photos_db.json          # Site Photos Metadata DB
│   ├── tests/                      # Pytest Integration & Unit Test Suite
│   ├── requirements.txt            # Python Dependencies
│   └── .env.example                # Backend Environment Variables Template
├── ConstructionLens/               # React Frontend Application (Vite)
│   ├── src/
│   │   ├── api/                    # Axios REST API Client Modules
│   │   ├── components/             # Reusable UI Components (Cards, Toggles, Layout, Modals)
│   │   ├── context/                # User & Workspace State Providers
│   │   ├── data/                   # Pricing & Mock Data Configurations
│   │   └── pages/                  # Page Views (SitePhotos, LandingLogin, PricingPage, Dashboard, etc.)
│   ├── package.json                # Frontend Dependencies
│   ├── vite.config.js              # Vite Proxy & Server Configuration
│   └── .env.example                # Frontend Environment Variables Template
├── .gitignore                      # Root Git Ignore Rules
└── README.md                       # Platform Documentation & Setup Guide
```

---

## ⚡ Quick Start & Local Setup

### Prerequisites
- **Python 3.12+**
- **Node.js 18+** & **npm**

---

### 1. Backend Setup (FastAPI)

1. Navigate to the `backend` directory:
   ```bash
   cd backend
   ```

2. Create and activate a Python virtual environment:
   ```bash
   # Windows (PowerShell)
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1

   # Linux/macOS
   python3 -m venv .venv
   source .venv/bin/activate
   ```

3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

4. Set up environment variables:
   ```bash
   cp .env.example .env
   ```
   *(Optionally add your `GROQ_API_KEY` in `.env` for live LLM generation; offline contextual fallback operates automatically if omitted.)*

5. Run the FastAPI development server:
   ```bash
   python -m uvicorn app.main:app --reload --port 8000
   ```
   - API Docs available at: `http://localhost:8000/docs`

---

### 2. Frontend Setup (React + Vite)

1. Open a new terminal and navigate to the `ConstructionLens` directory:
   ```bash
   cd ConstructionLens
   ```

2. Install dependencies:
   ```bash
   npm install
   ```

3. Set up environment variables:
   ```bash
   cp .env.example .env
   ```

4. Start the Vite development server:
   ```bash
   npm run dev
   ```
   - Application available at: `http://localhost:3000`
   - Standalone Pricing Route: `http://localhost:3000/pricing`

---

## 🧪 Running Automated Tests

To execute the backend test suite, navigate to `backend` with your virtual environment activated:

```bash
cd backend

# Run Enterprise Integration & Security Tests
python -m pytest tests/test_enterprise_integration.py

# Run Knowledge Copilot V2 Engine Tests
python -m pytest tests/test_copilot_v2.py

# Run Site Photo Management Module Tests
python -m pytest tests/test_photos.py

# Run All Tests
python -m pytest
```

---

## 📜 License & Hackathon Details

Built for **Data Centre EPC Audits & Handover Intelligence**.  
All rights reserved © 2026 ConstructionLens Platform.
