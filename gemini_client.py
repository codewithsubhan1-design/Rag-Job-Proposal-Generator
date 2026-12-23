import os
import streamlit as st
from google import genai


def _get_api_key():
    try:
        secret_key = st.secrets.get("AQ.Ab8RN6Iew9ayFlI7yrXq-K-9GS_stB1YaBNTxlAZj46r-rRVtA", "")
    except Exception:
        secret_key = ""
    return secret_key or os.getenv("AQ.Ab8RN6Iew9ayFlI7yrXq-K-9GS_stB1YaBNTxlAZj46r-rRVtA", "")


def generate_with_gemini(job_title, job_description, retrieved, model_name=None):
    """Generate a grounded proposal; return (proposal_text, generation_mode)."""
    api_key = _get_api_key()
    if not api_key:
        raise RuntimeError(
            "GEMINI_API_KEY is missing. Add it under Streamlit Cloud → App settings → Secrets, "
            "or set it in a local .env file."
        )

    model = model_name or os.getenv("GEMINI_MODEL", "gemini-2.5-flash")
    client = genai.Client(api_key=api_key)
    context_parts = []
    for item in retrieved:
        context_parts.append(
            f"TYPE: {item.get('type', 'unknown')}\n"
            f"TITLE: {item.get('title', '')}\n"
            f"SKILLS: {', '.join(item.get('skills', []))}\n"
            f"CONTENT: {item.get('content', '')}"
        )
    context = "\n\n".join(context_parts) if context_parts else "No matching knowledge records were found."

    prompt = f"""You are an expert Upwork proposal writer.

JOB TITLE:
{job_title}

JOB DESCRIPTION:
{job_description}

RETRIEVED KNOWLEDGE BASE:
{context}

Write a concise, highly personalized Upwork proposal.
Rules:
- Focus on the client's actual problem and requirements.
- Connect only genuinely relevant retrieved skills and experience to the job.
- Never invent clients, metrics, project outcomes, certifications, years of experience, or tools.
- If the knowledge base does not prove a claim, do not make that claim.
- Start with a specific, client-focused opening; avoid generic filler.
- Explain a practical approach in a few clear steps.
- End with one useful question.
- Keep the tone natural, confident and professional.
- Do not mention RAG, retrieval, the knowledge base, or that you are an AI.
- Output only the proposal, without a heading or commentary.
"""
    response = client.models.generate_content(model=model, contents=prompt)
    proposal = getattr(response, "text", None)
    if not proposal or not proposal.strip():
        raise RuntimeError("Gemini returned an empty response. Try again or check the selected model.")
    return proposal.strip(), f"Gemini · {model}"
