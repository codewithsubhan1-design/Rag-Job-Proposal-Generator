# RAG AI Upwork Proposal Generator — Streamlit Edition

A Streamlit application that retrieves relevant records from a local JSON knowledge base with TF-IDF + cosine similarity, then uses the Gemini API to draft a personalized Upwork proposal.

## Features
- Job title and full job-description input
- Local RAG-style retrieval using scikit-learn TF-IDF and cosine similarity
- Gemini proposal generation grounded in retrieved profile, project and skill records
- Editable proposal output and TXT download
- Expandable retrieved-context evidence with similarity scores
- Streamlit Secrets support for hosted deployment

## Run locally

1. Install Python 3.11+ (Python 3.14 may work when compatible wheels are available).
2. Install dependencies:
   ```bash
   python -m pip install -r requirements.txt
   ```
3. Copy `.env.example` to `.env` and add your Gemini API key.
4. Start the app:
   ```bash
   streamlit run app.py
   ```
5. Open the local URL shown in the terminal, usually `http://localhost:8501`.

## Deploy on Streamlit Community Cloud

1. Push this project to a GitHub repository.
2. In Streamlit Community Cloud, select the repository and branch.
3. Set **Main file path** to `app.py` (not `manage.py`).
4. Deploy the app.
5. Open **App settings → Secrets** and add:
   ```toml
   GEMINI_API_KEY = "your_actual_gemini_api_key"
   GEMINI_MODEL = "gemini-2.5-flash"
   ```
6. Save and reboot the app.

Do not commit `.env`, API keys, or `.streamlit/secrets.toml` to GitHub.

## Update your knowledge base

Edit `knowledge_base/knowledge.json`. It must remain a JSON list. Each record can contain:
- `type`: profile, project, experience, proposal_example, etc.
- `title`: short record name
- `skills`: list of skills/tools
- `tags`: list of relevant keywords
- `content`: factual description of your experience or example

Only add claims that accurately represent your real skills and work. The generator is instructed not to invent credentials or results.
