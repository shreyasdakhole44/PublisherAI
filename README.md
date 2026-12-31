<div align="center">


<img width="429" height="119" alt="publish" src="https://github.com/user-attachments/assets/810ebdc2-3149-4c49-8638-560e6ee5ef6d" />

### Every correction, verified from manuscript to final layout

![Python](https://img.shields.io/badge/Python-3.10+-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?logo=fastapi&logoColor=white)
![React](https://img.shields.io/badge/React-19-61DAFB?logo=react&logoColor=black)
![Databricks](https://img.shields.io/badge/Databricks-MLflow-FF3621?logo=databricks&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-green)

</div>

Submitted to the **STACK TRACE Zone Open Source Challenge**, .NET Conf Amravati co-hosted with DevConf Amravati. Individual entry by **Shreyas Prakash Dakhole**.

**Live demo:** ADD_DEMO_LINK

## 🎯 Problem

A book or article passes through several files (DOCX, PDF, EPUB, IDML). A correction made in one version can be silently lost or altered in the next, and manual proofreading across formats is slow.

## ✨ Features

- **Cross-format comparison:** parses DOCX, PDF, EPUB and IDML into a common structure, then aligns the text semantically. Raw `.indd` files must be exported to IDML first.
- **Correction tracking:** follows intended fixes across a chain of versions.
- **Confidence scoring:** rates matches and flags exceptions for review.
- **Competing finals:** compares candidate final files against a baseline.
- **Trust reports:** generates reports with PDF and HTML export.
- **AI assistant:** report briefing and chat using Llama 3.1 8B through NVIDIA NIM.
- **Authentication:** MongoDB Atlas, bcrypt password hashing and JWT sessions.

## ⚙️ How it works

```mermaid
flowchart LR
  A[DOCX / PDF / EPUB / IDML] --> B[Extraction] --> C[Semantic diff] --> D[Correction tracking]
  D --> E[Confidence scoring] --> F[Final comparison] --> G[Trust report]
  G -. metrics .-> H[(Databricks MLflow)]
```

See [WALKTHROUGH.md](WALKTHROUGH.md) for details.

## 🛠️ Tech stack

| Layer | Technologies |
|---|---|
| Backend | Python, FastAPI, python-docx, PyMuPDF, scikit-learn |
| Data | MongoDB Atlas (users), SQLite (reports and chat) |
| Frontend | React 19, TypeScript, Vite, React Router 7, Tailwind CSS 4, Framer Motion |
| AI | NVIDIA NIM |
| Observability | Databricks Managed MLflow |

## 🧱 Databricks integration

PublisherTrust AI uses **Managed MLflow on Databricks** (`ai-service/databricks_tracking.py`):

- **Pipeline tracking:** each `/pipeline/run` logs file count, duration, corrections, meaningful diffs, suppressed layout diffs and pending review items.
- **LLM tracing:** `mlflow.openai.autolog()` traces the assistant's calls, including prompts and responses.

Tracking is optional. Add these to `ai-service/.env`:

```
DATABRICKS_HOST=https://your-workspace.cloud.databricks.com
DATABRICKS_TOKEN=your_access_token
MLFLOW_EXPERIMENT_NAME=/Users/your-email/publishertrust
```

**Proof:** add your own screenshots as `docs/databricks/runs.png` and `docs/databricks/traces.png`, then link them here.

## IBM Bob usage

<!-- Fill this in with what you actually did in IBM Bob, then delete this comment. -->

| Task given to IBM Bob | What it produced | What I changed or accepted |
|---|---|---|
| ADD | ADD | ADD |

**Proof:** add screenshots to `docs/bob/` and link them here.

![IBM Bob session](docs/bob/session-1.png)

## 🚀 Setup

Requires Python 3.10+ and Node.js 20.19+ or 22.12+.

### Backend

```bash
cd ai-service
python -m venv venv
# Windows: venv\Scripts\activate
# macOS/Linux: source venv/bin/activate
pip install -r requirements.txt
uvicorn main:app --reload --port 8000
```

Create `ai-service/.env` before starting:

```
MONGO_URI=your_mongodb_connection_string
SECRET_KEY=a_long_random_string
NVIDIA_API_KEY=your_nvidia_api_key
```

API docs: http://localhost:8000/docs

### Frontend

```bash
cd frontend
npm install
npm run dev
```

Open http://localhost:5173. To use a deployed backend, set `VITE_API_URL`.

### Tests

```bash
cd ai-service
pytest tests
```

Sample documents are in `ai-service/demo_files/`.

## 📄 License

Released under the [MIT License](LICENSE).
