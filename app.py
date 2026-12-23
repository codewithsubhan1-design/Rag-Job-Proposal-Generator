from pathlib import Path
import os

import streamlit as st
from dotenv import load_dotenv

from rag_engine import retrieve, load_knowledge
from gemini_client import generate_with_gemini

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")

st.set_page_config(
    page_title="RAG Proposal Studio",
    page_icon="✦",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ----------------------------- Styling -------------------------------------
st.markdown("""
<style>
  @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Space+Grotesk:wght@500;600;700&display=swap');
  html, body, [class*="css"] { font-family: 'DM Sans', sans-serif; }
  .stApp { background: radial-gradient(circle at 85% 0%, #172554 0, #0b1220 32%, #080d18 75%); color: #e5e7eb; }
  [data-testid="stHeader"] { background: transparent; }
  .block-container { max-width: 1180px; padding-top: 2.2rem; padding-bottom: 3rem; }
  h1, h2, h3 { font-family: 'Space Grotesk', sans-serif !important; }
  .hero { padding: 1.7rem 1.9rem; border: 1px solid rgba(148,163,184,.2); border-radius: 22px; background: linear-gradient(120deg,rgba(30,41,59,.9),rgba(15,23,42,.72)); margin-bottom: 1.2rem; }
  .eyebrow { color: #93c5fd; letter-spacing: .14em; text-transform: uppercase; font-size: .72rem; font-weight: 700; }
  .hero h1 { font-size: clamp(2rem,4vw,3.1rem); line-height: 1.08; margin: .45rem 0; color: #f8fafc; }
  .hero p { color: #aab8cc; margin-bottom: 0; }
  .panel { border: 1px solid rgba(148,163,184,.2); background: rgba(15,23,42,.7); border-radius: 18px; padding: 1.2rem; }
  .metric { color: #94a3b8; font-size: .82rem; }
  .metric strong { display:block; color:#f8fafc; font:600 1.5rem 'Space Grotesk'; }
  div[data-testid="stButton"] button[kind="primary"] { background: linear-gradient(90deg,#2563eb,#4f46e5); border: 0; border-radius: 10px; min-height: 2.8rem; font-weight: 700; }
  div[data-testid="stTextArea"] textarea, div[data-testid="stTextInput"] input { background: #0b1324; color:#e5e7eb; border:1px solid #334155; border-radius:10px; }
  [data-testid="stSidebar"] { background: #0b1220; border-right:1px solid #1e293b; }
  .small-note { color:#94a3b8; font-size:.82rem; }
</style>
""", unsafe_allow_html=True)

# ----------------------------- Sidebar -------------------------------------
with st.sidebar:
    st.markdown("## ✦ Proposal Studio")
    st.caption("RAG-powered writing workspace")
    st.divider()
    st.markdown("**Generation settings**")
    top_k = st.slider("Knowledge items to retrieve", min_value=1, max_value=5, value=3)
    model_name = st.text_input("Gemini model", value=os.getenv("GEMINI_MODEL", "gemini-2.5-flash"))
    st.divider()
    api_key_present = bool(st.secrets.get("GEMINI_API_KEY", "") or os.getenv("GEMINI_API_KEY"))
    if api_key_present:
        st.success("Gemini API key detected")
    else:
        st.warning("Gemini API key not detected. Add it in Streamlit Secrets to enable AI generation.")
    st.markdown("**Knowledge base**")
    try:
        kb_count = len(load_knowledge())
        st.caption(f"{kb_count} knowledge records loaded")
    except Exception as exc:
        st.error(f"Knowledge base error: {exc}")

# ----------------------------- Main UI -------------------------------------
st.markdown("""
<div class="hero">
  <div class="eyebrow">AI-assisted freelance workflow</div>
  <h1>Write proposals with<br>context, not guesswork.</h1>
  <p>Paste an Upwork job post. Retrieve relevant evidence from your knowledge base and generate a tailored first draft with Gemini.</p>
</div>
""", unsafe_allow_html=True)

col_a, col_b = st.columns([1.15, .85], gap="large")
with col_a:
    st.markdown("### 01 · Job details")
    with st.form("proposal_form"):
        job_title = st.text_input("Job title", placeholder="e.g. Python Data Analyst for Sales Dashboard")
        job_description = st.text_area(
            "Job description",
            height=270,
            placeholder="Paste the client's complete job description here...",
        )
        submitted = st.form_submit_button("✦ Generate proposal", type="primary", use_container_width=True)
    st.caption("Tip: Include the client's deliverables, required skills, timeline and any questions in the original post.")

with col_b:
    st.markdown("### 02 · What this tool does")
    st.markdown("""
    <div class="panel">
      <p><b>① Understand</b><br><span class="small-note">Read the job title and requirements.</span></p>
      <p><b>② Retrieve</b><br><span class="small-note">Find relevant projects, skills and examples using TF-IDF similarity.</span></p>
      <p><b>③ Generate</b><br><span class="small-note">Ask Gemini to write a proposal grounded in retrieved context.</span></p>
      <p><b>④ Review</b><br><span class="small-note">Inspect the draft and its supporting knowledge before sending.</span></p>
    </div>
    """, unsafe_allow_html=True)

if submitted:
    if not job_title.strip() or not job_description.strip():
        st.error("Please enter both the job title and job description.")
    else:
        try:
            with st.spinner("Retrieving relevant knowledge and drafting your proposal..."):
                retrieved = retrieve(f"{job_title.strip()}\n{job_description.strip()}", top_k=top_k)
                proposal, generation_mode = generate_with_gemini(
                    job_title.strip(), job_description.strip(), retrieved, model_name=model_name.strip()
                )
            st.session_state["proposal_result"] = proposal
            st.session_state["retrieved_result"] = retrieved
            st.session_state["generation_mode"] = generation_mode
            st.session_state["last_job_title"] = job_title.strip()
            st.success("Proposal draft generated. Review it before sending.")
        except Exception as exc:
            st.error(f"Generation failed: {type(exc).__name__}: {exc}")

if "proposal_result" in st.session_state:
    st.divider()
    st.markdown("### 03 · Your proposal")
    mode = st.session_state.get("generation_mode", "Gemini")
    st.caption(f"Draft mode: {mode} · Job: {st.session_state.get('last_job_title', '')}")
    st.text_area("Editable proposal draft", value=st.session_state["proposal_result"], height=340, key="proposal_editor")
    st.download_button(
        "Download proposal as .txt",
        data=st.session_state["proposal_editor"],
        file_name="upwork_proposal_draft.txt",
        mime="text/plain",
    )

    st.markdown("### 04 · Retrieved knowledge")
    st.caption("These records were supplied to the generator as supporting context. Check that they genuinely match your experience.")
    for index, item in enumerate(st.session_state.get("retrieved_result", []), start=1):
        with st.expander(f"{index}. {item.get('title', 'Untitled')} · similarity {item.get('score', 0):.3f}"):
            st.write(f"**Type:** {item.get('type', 'N/A')}")
            st.write("**Skills:** " + ", ".join(item.get("skills", [])))
            st.write(item.get("content", ""))

st.divider()
st.markdown('<p class="small-note">RAG Proposal Studio · Always verify claims, skills and project details before submitting a proposal.</p>', unsafe_allow_html=True)
