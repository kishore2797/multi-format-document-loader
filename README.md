# 📄 Multi-Format Document Loader

> 🚀 A production-ready, full-stack document ingestion and parsing system that accepts **PDF, DOCX, TXT, and Markdown** files through a unified API. Each format is handled by a dedicated parser that extracts clean, structured text — then splits it into configurable chunks ready for **RAG pipelines, vector embeddings, semantic search, summarization, and Q&A systems**.

![Dashboard Preview](assets/dashboard-preview.png)

---

## 📑 Table of Contents

- [🎯 Purpose](#-purpose)
- [✨ Features](#-features)
- [🛠️ Tech Stack](#️-tech-stack)
- [🏗️ Architecture Overview](#️-architecture-overview)
- [📁 Project Structure](#-project-structure)
- [📋 Prerequisites](#-prerequisites)
- [⚙️ Installation](#️-installation)
- [▶️ How to Run](#️-how-to-run)
- [🔧 Environment Variables & Configuration](#-environment-variables--configuration)
- [🔑 Credentials & API Keys](#-credentials--api-keys)
- [📡 API Reference](#-api-reference)
- [🖥️ Frontend UI Guide](#️-frontend-ui-guide)
- [🔄 Document Processing Pipeline](#-document-processing-pipeline)
- [🔍 Parsers — Detailed Implementation](#-parsers--detailed-implementation)
- [✂️ Chunking Strategies — Detailed Implementation](#️-chunking-strategies--detailed-implementation)
- [📊 Data Models](#-data-models)
- [⚠️ Error Handling](#️-error-handling)
- [🧩 Extending with Custom Parsers](#-extending-with-custom-parsers)
- [🚧 Limitations & Known Constraints](#-limitations--known-constraints)
- [🛠️ Troubleshooting](#️-troubleshooting)

---

## 🎯 Purpose

Modern AI/ML workflows (RAG, LLM-powered search, document Q&A) require clean, structured text extracted from diverse file formats. The problem: every format needs different parsing logic — PDFs with tables break, DOCX styles get lost, encoding issues corrupt text files, and Markdown frontmatter gets ignored.

**This project solves that** by providing:

1. 📤 **One unified upload API** that accepts any supported format and returns a consistent JSON response.
2. 🧠 **Format-specific parsers** that understand each file type's structure — page boundaries in PDFs, heading hierarchies in DOCX, YAML frontmatter in Markdown, encoding detection in plain text.
3. ✂️ **Configurable text chunking** that breaks documents into embedding-ready segments using semantic, fixed-size, or sentence-based strategies.
4. 🖥️ **A visual dashboard** to upload, inspect, export, and manage parsed documents without writing code.

### 👥 Who Is This For?

- 🤖 **AI/ML Engineers** building RAG pipelines that ingest client-uploaded documents
- 💻 **Backend Developers** who need a document parsing microservice
- 📊 **Data Engineers** preparing text corpora for NLP tasks
- 🙋 **Anyone** who needs to extract structured text from mixed-format document collections

---

## ✨ Features

### 📄 Document Parsing
- 📕 **PDF**: Page-level text extraction, metadata (author, title, creation date, page count), password detection, corrupt file validation
- 📘 **DOCX**: Heading/paragraph extraction with style preservation, table content extraction, section hierarchy, core property metadata
- 📝 **TXT**: Automatic encoding detection (UTF-8, Latin-1, etc.), BOM stripping, line ending normalization
- 📗 **Markdown**: YAML frontmatter extraction, heading hierarchy, code block detection, link extraction, clean text conversion

### ✂️ Text Chunking
- 🧠 **Semantic** — Splits by document sections/headings; preserves logical boundaries
- 📏 **Fixed-size** — Character-count chunks with configurable overlap; uniform sizes for embedding
- 💬 **Sentence-based** — Splits on sentence boundaries; never cuts mid-sentence

### 📂 Document Management
- 📤 **Single & batch upload** (up to 20 files, 50MB each, 200MB per batch)
- 🔄 **Status tracking** through the full lifecycle: `uploaded → validating → parsing → chunking → ready`
- 🔁 **Retry failed parses** with different settings (force parser, force encoding, change chunking)
- 📦 **Export** in 4 formats: JSON, plain text, JSONL, CSV
- 🔍 **Filter & search** documents by status
- 🗑️ **Delete** individual documents or batches

### 💚 System Health
- 🩺 **Health endpoint** reporting parser availability and library versions
- 🧪 **Diagnostics endpoint** running live test parses with timing benchmarks

### 🖥️ Frontend Dashboard
- 🎯 **Drag-and-drop upload** with file type validation and chunking settings
- 📋 **Document list** with status badges, format tags, word counts, and action buttons
- 👁️ **Document viewer modal** with tabs: Overview, Full Text, Sections, Chunks
- 📋 **Copy-to-clipboard** for individual chunks
- 💚 **Health panel** showing real-time parser status and diagnostics
- 📊 **Statistics panel** with document/chunk counts

---

## 🛠️ Tech Stack

### ⚙️ Backend

| Component | Technology | Version | Purpose |
|-----------|-----------|---------|---------|
| **Web Framework** | FastAPI | ≥ 0.104.0 | Async REST API with auto-generated OpenAPI docs |
| **ASGI Server** | Uvicorn | ≥ 0.24.0 | High-performance async server |
| **Data Validation** | Pydantic | ≥ 2.5.0 | Request/response schema validation and serialization |
| **PDF Parser** | PyPDF2 | ≥ 3.0.0 | PDF text extraction with page-level control |
| **DOCX Parser** | python-docx | ≥ 1.0.0 | Word document parsing with style/structure preservation |
| **Markdown Parser** | markdown-it-py | ≥ 3.0.0 | Markdown-to-text with AST-based extraction |
| **Encoding Detection** | chardet | ≥ 5.2.0 | Automatic character encoding detection for text files |
| **File Type Detection** | python-magic | ≥ 0.4.27 | MIME type validation via libmagic |
| **Async File I/O** | aiofiles | ≥ 23.2.0 | Non-blocking file operations |
| **Sentence Tokenization** | NLTK | ≥ 3.8.0 | Natural language sentence boundary detection |
| **UUID Generation** | uuid6 | ≥ 2024.1.12 | Unique document and chunk identifiers |
| **File Upload** | python-multipart | ≥ 0.0.6 | Multipart form data parsing |

### 🎨 Frontend

| Component | Technology | Version | Purpose |
|-----------|-----------|---------|---------|
| **UI Framework** | React | 19.2.0 | Component-based UI |
| **Build Tool** | Vite | 7.3.1 | Fast HMR dev server and production bundler |
| **Styling** | Tailwind CSS | 4.1.18 | Utility-first CSS framework |
| **Icons** | Lucide React | 0.563.0 | Consistent SVG icon set |
| **HTTP Client** | Axios | 1.13.5 | Promise-based API requests with interceptors |
| **Linting** | ESLint | 9.39.1 | Code quality and style enforcement |

---

## 🏗️ Architecture Overview

```
┌─────────────────────────────────────────────────────────────┐
│                     FRONTEND (React + Vite)                 │
│                                                             │
│  ┌──────────┐  ┌──────────────┐  ┌────────────────────────┐ │
│  │UploadZone│  │DocumentList  │  │DocumentViewer (Modal)  │ │
│  │          │  │              │  │ - Overview tab          │ │
│  │ Drag&Drop│  │ Status badges│  │ - Full Text tab        │ │
│  │ Settings │  │ Filter bar   │  │ - Sections tab         │ │
│  └────┬─────┘  └──────┬───────┘  │ - Chunks tab           │ │
│       │               │          └───────────┬────────────┘ │
│  ┌────┴───────────────┴──────────────────────┴────────────┐ │
│  │                    api.js (Axios)                       │ │
│  └────────────────────────┬───────────────────────────────┘ │
└───────────────────────────┼─────────────────────────────────┘
                            │  Vite Proxy (/api → backend)
┌───────────────────────────┼─────────────────────────────────┐
│                     BACKEND (FastAPI)                        │
│                           │                                  │
│  ┌────────────────────────▼───────────────────────────────┐ │
│  │              API Routes Layer                          │ │
│  │  /api/upload    /api/documents    /api/health          │ │
│  └────────────────────────┬───────────────────────────────┘ │
│                           │                                  │
│  ┌────────────────────────▼───────────────────────────────┐ │
│  │            Processing Pipeline Service                 │ │
│  │  save → validate → parse → chunk → store               │ │
│  └──────┬─────────────────┬───────────────────┬───────────┘ │
│         │                 │                   │              │
│  ┌──────▼──────┐  ┌──────▼──────┐  ┌─────────▼──────────┐  │
│  │  Parser     │  │  Chunking   │  │  Document Store     │  │
│  │  Registry   │  │  Engine     │  │  (In-Memory +       │  │
│  │             │  │             │  │   Filesystem)        │  │
│  │ PDFParser   │  │ Semantic    │  └────────────────────┘   │
│  │ DOCXParser  │  │ Fixed-size  │                           │
│  │ TXTParser   │  │ Sentence    │                           │
│  │ MDParser    │  │             │                           │
│  └─────────────┘  └─────────────┘                           │
└─────────────────────────────────────────────────────────────┘
```

---

## 📁 Project Structure

```
multi-format-document-loader/
│
├── backend/                          # Python FastAPI backend
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py                   # FastAPI app entry point, CORS, router registration
│   │   ├── config.py                 # App-wide configuration (limits, paths, defaults)
│   │   │
│   │   ├── api/
│   │   │   ├── __init__.py
│   │   │   └── routes/
│   │   │       ├── __init__.py
│   │   │       ├── upload.py         # POST /api/upload, POST /api/upload/batch
│   │   │       ├── documents.py      # GET/DELETE /api/documents/*, export, retry
│   │   │       └── health.py         # GET /api/health, GET /api/health/diagnostics
│   │   │
│   │   ├── parsers/
│   │   │   ├── __init__.py
│   │   │   ├── base.py              # BaseParser ABC + ParseResult dataclass
│   │   │   ├── pdf_parser.py        # PDFParser — PyPDF2-based extraction
│   │   │   ├── docx_parser.py       # DOCXParser — python-docx-based extraction
│   │   │   ├── txt_parser.py        # TXTParser — encoding-aware text extraction
│   │   │   ├── markdown_parser.py   # MarkdownParser — markdown-it-py + frontmatter
│   │   │   └── registry.py          # ParserRegistry — dynamic parser lookup
│   │   │
│   │   ├── chunking/
│   │   │   ├── __init__.py
│   │   │   ├── strategies.py        # fixed_size_chunks, semantic_chunks, sentence_chunks
│   │   │   └── chunker.py           # chunk_document() — strategy dispatcher
│   │   │
│   │   ├── models/
│   │   │   ├── __init__.py
│   │   │   ├── document.py          # Core Pydantic models (DocumentRecord, Chunk, etc.)
│   │   │   └── schemas.py           # API request/response schemas
│   │   │
│   │   └── services/
│   │       ├── __init__.py
│   │       ├── pipeline.py          # process_document(), retry_document()
│   │       └── storage.py           # DocumentStore (in-memory + filesystem)
│   │
│   ├── uploads/                      # Uploaded files stored here (auto-created)
│   ├── requirements.txt              # Python dependencies
│   └── venv/                         # Python virtual environment (not committed)
│
├── frontend/                         # React + Vite frontend
│   ├── public/
│   ├── src/
│   │   ├── components/
│   │   │   ├── UploadZone.jsx       # Drag-and-drop file upload + chunking settings
│   │   │   ├── DocumentList.jsx     # Document cards with status, actions
│   │   │   ├── DocumentViewer.jsx   # Full document detail modal (4 tabs)
│   │   │   └── HealthPanel.jsx      # System health + diagnostics display
│   │   │
│   │   ├── api.js                   # Centralized Axios API client (all endpoints)
│   │   ├── App.jsx                  # Root component — state management, layout
│   │   ├── App.css                  # (Empty — Tailwind handles all styling)
│   │   ├── index.css                # Tailwind CSS import
│   │   └── main.jsx                 # React DOM entry point
│   │
│   ├── index.html                   # HTML shell
│   ├── vite.config.js               # Vite config: React plugin, Tailwind, API proxy
│   ├── package.json                 # Node dependencies
│   └── package-lock.json
│
├── multi-format-document-loader-user-story.md   # Original user story document
└── README.md                         # This file
```

---

## 📋 Prerequisites

| Requirement | Minimum Version | Check Command |
|-------------|----------------|---------------|
| **Python** | 3.11+ | `python3 --version` |
| **Node.js** | 18+ | `node --version` |
| **npm** | 9+ | `npm --version` |
| **libmagic** | Any | `brew install libmagic` (macOS) or `apt-get install libmagic1` (Ubuntu) |

> **libmagic** is required by `python-magic` for MIME type detection during file validation. Without it, `python-magic` will throw an import error.

### 🔧 Installing libmagic

**macOS (Homebrew):**
```bash
brew install libmagic
```

**Ubuntu / Debian:**
```bash
sudo apt-get install libmagic1
```

**Windows:**
```bash
pip install python-magic-bin
```
(This bundles the libmagic DLL — replace `python-magic` with `python-magic-bin` in `requirements.txt`)

---

## ⚙️ Installation

### 1️⃣ Clone the Repository

```bash
git clone <your-repo-url>
cd multi-format-document-loader
```

### 2️⃣ Backend Setup

```bash
cd backend

# Create and activate virtual environment
python3 -m venv venv
source venv/bin/activate        # macOS / Linux
# venv\Scripts\activate          # Windows

# Install Python dependencies
pip install -r requirements.txt
```

**📦 What gets installed** (13 packages + transitive dependencies):
- `fastapi` + `uvicorn` — Web framework and ASGI server
- `python-multipart` — Multipart form file upload parsing
- `PyPDF2` — PDF text extraction
- `python-docx` — DOCX parsing
- `markdown-it-py` — Markdown parsing
- `chardet` — Encoding detection
- `pydantic` — Data validation
- `python-magic` — MIME type detection
- `aiofiles` — Async file I/O
- `uuid6` — UUID generation
- `nltk` — Sentence tokenization

### 3️⃣ Frontend Setup

```bash
cd frontend

# Install Node dependencies
npm install
```

**📦 What gets installed** (6 runtime + 7 dev dependencies):
- `react` + `react-dom` — UI framework
- `tailwindcss` + `@tailwindcss/vite` — Styling
- `axios` — HTTP client
- `lucide-react` — Icons
- `vite` + `@vitejs/plugin-react` — Build tooling
- `eslint` + plugins — Linting

---

## ▶️ How to Run

### 🧑‍💻 Development Mode (Two Terminals)

**🖥️ Terminal 1 — Backend:**
```bash
cd backend
source venv/bin/activate
uvicorn app.main:app --reload --port 8001
```

**🎨 Terminal 2 — Frontend:**
```bash
cd frontend
npm run dev
```

### 🌐 Access Points

| Service | URL | Description |
|---------|-----|-------------|
| **Frontend** | http://localhost:5173 | Main application UI |
| **Backend API** | http://localhost:8001 | REST API (direct access) |
| **API Docs (Swagger)** | http://localhost:8001/docs | Interactive API documentation |
| **API Docs (ReDoc)** | http://localhost:8001/redoc | Alternative API documentation |

> The frontend dev server (Vite) proxies all `/api/*` requests to the backend automatically. You interact with the app entirely through the frontend URL.

### 🏭 Production Build

```bash
cd frontend
npm run build        # Outputs to frontend/dist/
npm run preview      # Preview production build locally
```

### 🔀 Changing the Backend Port

If port 8001 is occupied, start the backend on another port and update the frontend proxy:

1. Start backend: `uvicorn app.main:app --reload --port <YOUR_PORT>`
2. Edit `frontend/vite.config.js` → change `target: 'http://localhost:<YOUR_PORT>'`
3. Restart the frontend dev server

---

## 🔧 Environment Variables & Configuration

The backend uses environment variables with sensible defaults. **No `.env` file is required** — all values have built-in defaults.

| Variable | Default | Description |
|----------|---------|-------------|
| `MAX_FILE_SIZE` | `52428800` (50 MB) | Maximum single file upload size in bytes |
| `MAX_BATCH_SIZE` | `209715200` (200 MB) | Maximum total batch upload size in bytes |
| `MAX_BATCH_FILES` | `20` | Maximum number of files per batch upload |
| `CLEANUP_AFTER_HOURS` | `24` | Hours before uploaded files are eligible for cleanup |
| `CORS_ORIGINS` | `http://localhost:5173,http://localhost:3000` | Comma-separated allowed CORS origins |

### 🔄 Overriding Defaults

```bash
# Example: increase file size limit to 100MB and allow a custom frontend origin
MAX_FILE_SIZE=104857600 CORS_ORIGINS="http://localhost:5173,http://myapp.com" \
  uvicorn app.main:app --reload --port 8001
```

### 📌 Hardcoded Configuration (in `backend/app/config.py`)

| Setting | Value | Description |
|---------|-------|-------------|
| `SUPPORTED_EXTENSIONS` | `.pdf`, `.docx`, `.txt`, `.md` | Allowed file types |
| `DEFAULT_CHUNK_SIZE` | `1000` characters | Default chunk size |
| `DEFAULT_CHUNK_OVERLAP` | `200` characters | Default overlap between chunks |
| `DEFAULT_CHUNK_STRATEGY` | `semantic` | Default chunking strategy |
| `MAX_RETRIES` | `3` | Maximum retry attempts per document |
| `UPLOAD_DIR` | `backend/uploads/` | File storage directory (auto-created) |

---

## 🔑 Credentials & API Keys

### ✅ No API Keys Required

This application is **entirely self-contained** and runs locally. It does **not** call any external APIs, cloud services, or third-party authentication providers.

- **No OpenAI / LLM API keys** — This is a document parsing tool, not an LLM application. It prepares documents *for* LLM pipelines but does not call any LLM itself.
- **No database credentials** — Storage is in-memory (Python dict) + local filesystem. No database server needed.
- **No cloud storage keys** — Files are stored in the local `backend/uploads/` directory.
- **No authentication** — The app has no login system. It is designed for local development and internal use.

### 🔗 If You Integrate This Into a Larger System

If you deploy this as a microservice or add authentication later, you would need:

| Integration | What You'd Need | Where to Get It |
|-------------|-----------------|-----------------|
| **Cloud deployment** | Hosting provider account (Render, Railway, AWS, etc.) | Provider's signup page |
| **Persistent storage** | PostgreSQL/MongoDB connection string | Your database provider |
| **Authentication** | JWT secret key or OAuth provider credentials | Generate with `openssl rand -hex 32` or OAuth provider dashboard |
| **Cloud file storage** | AWS S3 / GCS bucket credentials | AWS Console → IAM → Create Access Key |

---

## 📡 API Reference

### 🏠 Root

```
GET /
```
Returns app name, version, docs URL, and supported formats.

---

### 📤 Upload Endpoints

#### 📄 Upload Single Document

```
POST /api/upload
Content-Type: multipart/form-data
```

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `file` | File | *required* | The document file |
| `chunk_strategy` | string | `semantic` | Chunking strategy: `semantic`, `fixed`, `sentence` |
| `chunk_size` | integer | `1000` | Target chunk size in characters |
| `chunk_overlap` | integer | `200` | Overlap between consecutive chunks in characters |

**Response:**
```json
{
  "document_id": "cab53250-b310-4123-887e-31d0e9371fbf",
  "filename": "report.pdf",
  "status": "ready",
  "message": "Document processed successfully"
}
```

#### 📦 Upload Batch

```
POST /api/upload/batch
Content-Type: multipart/form-data
```

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `files` | File[] | *required* | Multiple document files (max 20) |
| `chunk_strategy` | string | `semantic` | Applied to all files in the batch |
| `chunk_size` | integer | `1000` | Applied to all files |
| `chunk_overlap` | integer | `200` | Applied to all files |

**Response:**
```json
{
  "batch_id": "a1b2c3d4-...",
  "total_files": 3,
  "accepted": 2,
  "rejected": 1,
  "files": [
    { "document_id": "...", "filename": "doc.pdf", "status": "accepted", "message": "Processed" },
    { "document_id": "", "filename": "image.png", "status": "rejected", "message": "Unsupported format: .png" }
  ]
}
```

---

### 📂 Document Endpoints

#### 📋 List Documents

```
GET /api/documents?status=ready&limit=50&offset=0
```

| Param | Type | Default | Description |
|-------|------|---------|-------------|
| `status` | string | *none* | Filter: `uploaded`, `validating`, `parsing`, `chunking`, `ready`, `failed` |
| `limit` | integer | `50` | Max results (1–200) |
| `offset` | integer | `0` | Pagination offset |

#### 🔍 Get Document (Full Detail)

```
GET /api/documents/{document_id}
```

Returns the complete document including metadata, full text, sections, all chunks, and parsing info.

#### 📊 Get Document Status

```
GET /api/documents/{document_id}/status
```

Returns lightweight status check. For failed documents, includes `error`, `error_type`, and `suggested_action`.

#### 📦 Export Document

```
GET /api/documents/{document_id}/export?format=json
```

| Format | Content-Type | Description |
|--------|-------------|-------------|
| `json` | `application/json` | Full document response as JSON |
| `text` | `text/plain` | Raw extracted text only |
| `jsonl` | `application/jsonl` | One JSON object per chunk, one per line |
| `csv` | `text/csv` | Sections exported as CSV (heading, level, type, text) |

#### 🔁 Retry Failed Document

```
POST /api/documents/{document_id}/retry
Content-Type: application/json
```

```json
{
  "force_parser": "txt",
  "force_encoding": "utf-8",
  "chunking": {
    "strategy": "fixed",
    "chunk_size": 500,
    "overlap": 100
  }
}
```

All fields are optional. Maximum 3 retries per document.

#### 🗑️ Delete Document

```
DELETE /api/documents/{document_id}
```

Removes the document record and deletes the uploaded file from disk.

---

### 💚 Health Endpoints

#### 🩺 Health Check

```
GET /api/health
```

Returns parser availability, library versions (PyPDF2, python-docx, markdown-it-py, chardet), and supported formats.

#### 🧪 Diagnostics

```
GET /api/health/diagnostics
```

Runs live test parses for TXT and Markdown parsers, reports pass/fail status and execution time in milliseconds. PDF and DOCX parsers report registration status (they require real files to test).

---

## 🖥️ Frontend UI Guide

### 📐 Layout

The UI uses a **3-column responsive grid**:

- **Left column (1/3)**: Upload zone, health panel, statistics
- **Right column (2/3)**: Document list with filter bar

### 📤 Upload Zone

1. **Drag and drop** files onto the dashed upload area, or **click to browse**
2. Select a **chunking strategy** (Semantic / Fixed / Sentence)
3. Configure **chunk size** and **overlap** (optional — defaults are 1000/200)
4. Click **Upload** — the file is sent to the backend, parsed, chunked, and appears in the document list

### 📋 Document List

Each document card shows:
- **Format badge** (PDF / DOCX / TXT / MD) with color coding
- **Status badge** (Ready = green, Failed = red, Processing = yellow)
- **Filename**, word count, chunk count
- **Actions**: View (eye icon), Delete (trash icon), Retry (for failed docs)

### 👁️ Document Viewer Modal

Click the **View** button on any document to open a full-screen modal with 4 tabs:

| Tab | Content |
|-----|---------|
| **Overview** | Metadata (title, author, dates, page count, word count, encoding), parsing info, error details |
| **Full Text** | Complete extracted text with copy button |
| **Sections** | Heading hierarchy with level indicators and section text |
| **Chunks** | All chunks with index, character count, token estimate, section heading, position — each with copy button |

### 💚 Health Panel

Shows real-time backend status:
- **Green dot** = all parsers healthy
- **Red dot** = one or more parsers unavailable
- Lists each parser with its status
- **Run Diagnostics** button triggers live test parses

### 📊 Statistics Panel

Four metric cards: Total Documents, Ready, Failed, Total Chunks.

---

## 🔄 Document Processing Pipeline

Every uploaded document goes through this exact sequence:

```
Upload received
    │
    ▼
1. UPLOADED — File saved to backend/uploads/{document_id}/{filename}
    │
    ▼
2. VALIDATING — Extension check → Parser lookup → Parser.validate()
    │           (checks: file exists, not empty, not corrupt, not password-protected)
    │
    ▼
3. PARSING — Parser.parse() extracts:
    │         • full_text (clean, concatenated text)
    │         • sections[] (heading, level, text, type)
    │         • metadata (title, author, dates, page count, word count, encoding)
    │         • parsing_info (parser used, warnings, processing time)
    │
    ▼
4. CHUNKING — chunk_document() splits full_text using selected strategy:
    │          • Each chunk gets: chunk_id, index, text, char_count,
    │            token_count_estimate, section_heading, position_in_document
    │
    ▼
5. READY — Document stored in memory, available via all API endpoints
```

If any step fails, the document moves to `FAILED` status with a descriptive error message, error type classification, and suggested remediation action.

---

## 🔍 Parsers — Detailed Implementation

### 📕 PDFParser (`parsers/pdf_parser.py`)

- **Library**: PyPDF2 ≥ 3.0.0
- **Validation**: Checks PDF magic bytes (`%PDF`), detects password protection, catches corrupt file errors
- **Extraction**: Iterates pages via `PdfReader`, extracts text per page, tracks page boundaries
- **Metadata**: Title, author, subject, creator, creation date, modification date, page count
- **Sections**: Each page becomes a section with heading "Page N"
- **Edge cases**: Empty pages are skipped, encrypted PDFs return a clear error

### 📘 DOCXParser (`parsers/docx_parser.py`)

- **Library**: python-docx ≥ 1.0.0
- **Validation**: Checks ZIP file integrity (DOCX is a ZIP archive), catches `BadZipFile`
- **Extraction**: Iterates paragraphs, detects heading styles (`Heading 1`, `Heading 2`, etc.), extracts table content
- **Metadata**: Title, author, created/modified dates from core properties, word/char/line counts
- **Sections**: Built from heading hierarchy — each heading starts a new section containing all paragraphs until the next heading
- **Edge cases**: Documents with no headings produce a single "Document" section

### 📝 TXTParser (`parsers/txt_parser.py`)

- **Library**: chardet ≥ 5.2.0
- **Validation**: Checks file is not empty
- **Extraction**: Detects encoding using chardet, strips BOM (Byte Order Mark), normalizes line endings (`\r\n` → `\n`)
- **Metadata**: Detected encoding, confidence score, word/char/line counts, file size
- **Sections**: Splits on double newlines (`\n\n`) to create paragraph-level sections
- **Edge cases**: Falls back to UTF-8 if chardet confidence is below threshold

### 📗 MarkdownParser (`parsers/markdown_parser.py`)

- **Library**: markdown-it-py ≥ 3.0.0
- **Validation**: Checks file is not empty
- **Extraction**: Parses YAML frontmatter (between `---` delimiters), walks markdown-it AST to extract headings, code blocks, links, and body text
- **Metadata**: Title, author, date from frontmatter; heading count, code block count, link count
- **Sections**: Built from heading hierarchy — `# H1` creates level-1 sections, `## H2` creates level-2, etc.
- **Edge cases**: Documents with no headings produce a single section; code blocks are preserved with language annotation `[Code (python)]`

---

## ✂️ Chunking Strategies — Detailed Implementation

All strategies are in `chunking/strategies.py` and produce `Chunk` objects with consistent fields.

### 🧠 Semantic Chunking (`semantic_chunks`)

1. Uses the document's `sections[]` array as natural split points
2. Each section becomes one chunk (preserving logical boundaries)
3. If a section exceeds `chunk_size`, it is sub-chunked with overlap
4. Falls back to fixed-size chunking if the document has ≤ 1 section
5. **Best for**: Structured documents with headings (DOCX, Markdown)

### 📏 Fixed-Size Chunking (`fixed_size_chunks`)

1. Walks through `full_text` in `chunk_size`-character steps
2. Each chunk overlaps with the previous by `overlap` characters
3. Tracks which section heading each chunk falls under
4. **Best for**: Uniform chunk sizes needed for embedding models with token limits

### 💬 Sentence Chunking (`sentence_chunks`)

1. Splits text on sentence boundaries using regex (`(?<=[.!?])\s+`)
2. Accumulates sentences until `chunk_size` is reached
3. Overlap is maintained by keeping trailing sentences from the previous chunk
4. Never cuts in the middle of a sentence
5. Falls back to fixed-size if no sentence boundaries are found
6. **Best for**: Natural prose without clear structural headings

### 🔢 Token Estimation

All chunks include `token_count_estimate` calculated as `len(text) // 4` (rough approximation for English text at ~4 characters per token). This is useful for staying within LLM context windows.

---

## 📊 Data Models

### 📄 DocumentRecord (Internal Storage)

| Field | Type | Description |
|-------|------|-------------|
| `document_id` | string (UUID) | Unique identifier |
| `filename` | string | Internal filename (`{uuid}.{ext}`) |
| `original_filename` | string | User's original filename |
| `format` | enum | `pdf`, `docx`, `txt`, `md` |
| `status` | enum | `uploaded`, `validating`, `parsing`, `chunking`, `ready`, `failed` |
| `file_path` | string | Absolute path to stored file |
| `metadata` | DocumentMetadata | Extracted metadata |
| `content` | DocumentContent | Full text + sections |
| `chunks` | Chunk[] | Array of text chunks |
| `parsing` | ParsingInfo | Parser used, warnings, timing |
| `error` | string | Error message (if failed) |
| `error_type` | enum | Error classification (if failed) |
| `created_at` | ISO datetime | Upload timestamp |
| `retry_count` | integer | Number of retry attempts |
| `batch_id` | string | Batch identifier (if batch upload) |

### ✂️ Chunk

| Field | Type | Description |
|-------|------|-------------|
| `chunk_id` | string (UUID) | Unique chunk identifier |
| `chunk_index` | integer | 0-based position in chunk sequence |
| `text` | string | The chunk text content |
| `char_count` | integer | Character count |
| `token_count_estimate` | integer | Estimated token count (~chars/4) |
| `page_number` | integer | Source page (PDF only) |
| `section_heading` | string | Heading of the section this chunk belongs to |
| `position_in_document` | float | 0.0–1.0 position within the full document |

---

## ⚠️ Error Handling

### 🚨 Error Types

| Error Type | Cause | Suggested Action |
|------------|-------|-----------------|
| `CORRUPT_FILE` | File is damaged or malformed | Re-save the file and re-upload |
| `PASSWORD_PROTECTED` | PDF is encrypted | Remove password protection and re-upload |
| `EMPTY_FILE` | File has zero bytes | Check the file and re-upload |
| `UNSUPPORTED_FORMAT` | Extension not in `.pdf`, `.docx`, `.txt`, `.md` | Use a supported format |
| `PARSE_ERROR` | Parser threw an exception | Retry with different parser or settings |
| `FILE_TOO_LARGE` | Exceeds `MAX_FILE_SIZE` | Reduce file size or increase the limit |
| `ENCODING_ERROR` | Text encoding could not be detected | Retry with `force_encoding` parameter |

### 📬 HTTP Status Codes

| Code | Meaning |
|------|---------|
| `200` | Success |
| `400` | Bad request (unsupported format, empty file, invalid params) |
| `404` | Document or batch not found |
| `413` | File too large |
| `500` | Internal server error |

---

## 🧩 Extending with Custom Parsers

The parser system is designed for extensibility via the `BaseParser` abstract class and `ParserRegistry`.

### 1️⃣ Step 1: Create a Parser

```python
# backend/app/parsers/csv_parser.py
from pathlib import Path
from app.parsers.base import BaseParser, ParseResult
from app.models.document import DocumentContent, DocumentMetadata, ParsingInfo, Section

class CSVParser(BaseParser):
    def supported_extensions(self) -> list[str]:
        return [".csv"]

    def validate(self, file_path: Path) -> tuple[bool, str | None]:
        is_valid, error = super().validate(file_path)
        if not is_valid:
            return is_valid, error
        # Add CSV-specific validation here
        return True, None

    def parse(self, file_path: Path, **kwargs) -> ParseResult:
        import csv
        text = file_path.read_text()
        reader = csv.reader(text.splitlines())
        rows = list(reader)

        content = DocumentContent(
            full_text=text,
            sections=[Section(heading=f"Row {i}", level=1, text=",".join(row)) for i, row in enumerate(rows)],
        )
        metadata = DocumentMetadata(
            word_count=len(text.split()),
            char_count=len(text),
            line_count=len(rows),
            file_size=file_path.stat().st_size,
        )
        parsing_info = ParsingInfo(parser_used="CSVParser")

        return ParseResult(content=content, metadata=metadata, parsing_info=parsing_info)
```

### 2️⃣ Step 2: Register It

```python
# In backend/app/parsers/registry.py, add to create_default_registry():
from app.parsers.csv_parser import CSVParser

registry.register(".csv", CSVParser())
```

### 3️⃣ Step 3: Allow the Extension

```python
# In backend/app/config.py:
SUPPORTED_EXTENSIONS = {".pdf", ".docx", ".txt", ".md", ".csv"}
```

---

## 🚧 Limitations & Known Constraints

| Limitation | Detail |
|------------|--------|
| **In-memory storage** | Document records are stored in a Python dict. Restarting the backend clears all data. Uploaded files persist on disk in `backend/uploads/`. |
| **No authentication** | No user accounts, API keys, or access control. Designed for local/internal use. |
| **Synchronous parsing** | Documents are parsed synchronously in the request handler. Very large files may cause slow responses. |
| **No OCR** | PDF text extraction is text-layer only. Scanned PDFs (image-based) will return empty text. |
| **No table extraction** | PDF tables are extracted as raw text, not structured data. DOCX tables are extracted as concatenated cell text. |
| **Token estimates are approximate** | Token count uses `chars / 4` heuristic. Actual tokenizer counts (tiktoken, etc.) will differ. |
| **Single-server only** | No horizontal scaling, no message queue, no distributed processing. |

---

## 🛠️ Troubleshooting

### 🔴 Backend won't start: `Address already in use`

Another process is using the port. Either kill it or use a different port:
```bash
lsof -ti:8001 | xargs kill -9    # Kill process on port 8001
# OR
uvicorn app.main:app --reload --port 8002
```

### 🔴 `ModuleNotFoundError: No module named 'magic'`

Install libmagic system library:
```bash
brew install libmagic          # macOS
sudo apt-get install libmagic1 # Ubuntu
```

### 🟡 Frontend shows "Failed to load documents"

- Verify the backend is running: `curl http://localhost:8001/api/health`
- Check the proxy target in `frontend/vite.config.js` matches the backend port
- Restart the frontend dev server after changing `vite.config.js`

### 🟡 PDF upload returns empty text

The PDF likely contains scanned images, not a text layer. PyPDF2 cannot OCR. Consider pre-processing with an OCR tool (Tesseract) before uploading.

### 🟡 Encoding errors on TXT files

Try retrying the document with a forced encoding:
```bash
curl -X POST http://localhost:8001/api/documents/{id}/retry \
  -H "Content-Type: application/json" \
  -d '{"force_encoding": "latin-1"}'
```

### 🟡 CORS errors in browser console

Add your frontend origin to the `CORS_ORIGINS` environment variable:
```bash
CORS_ORIGINS="http://localhost:5173,http://localhost:3000,http://your-origin" \
  uvicorn app.main:app --reload --port 8001
```
