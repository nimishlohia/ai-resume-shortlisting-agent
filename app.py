"""Streamlit app for the AI Resume Shortlisting Agent."""

from __future__ import annotations

import time
from pathlib import Path
from uuid import uuid4

import streamlit as st

from src.agents.crew_pipeline import run_pipeline
from src.database.override_repository import OverrideRepository
from src.parsers.resume_parser import parse_resume
from src.reports.pdf_generator import PDFReportGenerator
from src.security.validators import MAX_FILE_SIZE_BYTES, validate_file_type

UPLOAD_DIR = Path("uploads")
DEFAULT_OUTPUT_DIR = Path("outputs")
RUBRIC_FIELDS = (
    ("skills_match", "Skills Match"),
    ("experience_relevance", "Experience Relevance"),
    ("education_and_certs", "Education & Certifications"),
    ("projects_portfolio", "Projects / Portfolio"),
    ("communication_quality", "Communication Quality"),
)


def main() -> None:
    st.set_page_config(page_title="AI Resume Shortlisting Agent", layout="wide", page_icon="📄")
    
    st.title("📄 AI Resume Shortlisting Agent")
    st.markdown("### JD-aligned resume parsing, scoring, ranking, and shortlisting.")
    st.markdown("""
        **Workflow:** 
        Upload JD ⬇️ Upload Resumes ⬇️ AI Screening ⬇️ Ranking ⬇️ Report Generation
    """)
    st.divider()

    st.header("1. Input Data")
    col1, col2 = st.columns([1, 1])
    with col1:
        uploaded_jd = st.file_uploader(
            "Upload Job Description (.pdf, .docx, .txt)",
            type=["pdf", "docx", "txt"],
        )
        jd_text_manual = st.text_area("Or Paste Job Description (Fallback)", height=150, placeholder="Paste job description here...")
    with col2:
        uploaded_resumes = st.file_uploader(
            "Upload Resumes (Required, PDF/DOCX)",
            type=["pdf", "docx"],
            accept_multiple_files=True,
        )
        linkedin_url = st.text_input("Optional LinkedIn URL", placeholder="https://linkedin.com/in/...")
        
        st.subheader("Report Output Settings")
        output_folder_input = st.text_input("Report Save Folder (Optional)", placeholder="e.g., C:/Reports or ./outputs")

    st.divider()
    
    if st.button("Analyze Candidates", type="primary", use_container_width=True):
        if not uploaded_jd and not jd_text_manual.strip():
            st.warning("Please upload a Job Description file or paste the text.")
            return
        if not uploaded_resumes:
            st.warning("Please upload at least one PDF or DOCX resume.")
            return

        with st.status("Running AI Pipeline...", expanded=True) as status:
            try:
                st.write("Extracting Job Description...")
                final_jd_text = ""
                if uploaded_jd:
                    try:
                        final_jd_text = _extract_uploaded_file(uploaded_jd)
                        st.write(f"✅ Parsed JD: {uploaded_jd.name}")
                    except Exception as e:
                        st.error(f"❌ Failed to parse JD: {e}")
                        status.update(label="Analysis failed.", state="error", expanded=True)
                        return
                else:
                    final_jd_text = jd_text_manual.strip()
                    st.write("✅ Using manually pasted JD.")

                time.sleep(0.5)
                
                st.write("Extracting resume text...")
                resume_texts = []
                for uploaded_resume in uploaded_resumes:
                    try:
                        text = _extract_uploaded_file(uploaded_resume)
                        resume_texts.append(text)
                        st.write(f"✅ Parsed {uploaded_resume.name}")
                    except Exception as e:
                        st.error(f"❌ Failed to parse {uploaded_resume.name}: {e}")
                
                if not resume_texts:
                    status.update(label="Analysis failed.", state="error", expanded=True)
                    st.error("No resumes could be parsed. Aborting.")
                    return
                
                if linkedin_url.strip():
                    resume_texts.append(f"LinkedIn Profile URL: {linkedin_url.strip()}")
                    st.write("✅ Included LinkedIn URL")
                
                st.write("Parsing resumes...")
                time.sleep(0.5)
                st.write("Running semantic matching...")
                time.sleep(0.5)
                st.write("Scoring candidates...")
                time.sleep(0.5)
                st.write("Ranking candidates...")

                ranked_candidates = run_pipeline(final_jd_text, resume_texts)
                
                st.session_state["ranked_candidates"] = ranked_candidates
                status.update(label="Analysis complete!", state="complete", expanded=False)
                st.success("Candidate analysis completed successfully.")
                
            except Exception as exc:
                status.update(label="Analysis failed.", state="error", expanded=True)
                st.error(f"Pipeline error: {exc}")

    ranked_candidates = st.session_state.get("ranked_candidates", [])
    if ranked_candidates:
        st.divider()
        _display_ranked_candidates(ranked_candidates)
        st.divider()
        col1, col2 = st.columns([1, 1])
        with col1:
            _display_human_override(ranked_candidates)
        with col2:
            _display_pdf_generation(ranked_candidates, output_folder_input)


def _extract_uploaded_file(uploaded_file: object) -> str:
    """Validate, save, and parse an uploaded file (JD or Resume)."""
    filename = Path(uploaded_file.name).name
    file_validation = validate_file_type(filename)
    if not file_validation.is_valid:
        raise ValueError("; ".join(file_validation.errors))
    if uploaded_file.size > MAX_FILE_SIZE_BYTES:
        raise ValueError(f"Exceeds the maximum upload size.")

    UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
    safe_path = UPLOAD_DIR / f"{uuid4().hex}_{filename}"
    safe_path.write_bytes(uploaded_file.getbuffer())
    return parse_resume(safe_path)


def _display_ranked_candidates(candidates: list[dict]) -> None:
    """Render ranked candidates and scoring details."""
    st.header("2. Ranked Candidates")
    
    for candidate in candidates:
        rec = candidate.get('recommendation', 'Consider')
        if rec == 'Hire':
            rec_color = "green"
        elif rec == 'No Hire':
            rec_color = "red"
        else:
            rec_color = "orange"
            
        with st.container(border=True):
            col1, col2, col3, col4 = st.columns([1, 3, 2, 2])
            with col1:
                st.metric("Rank", f"#{candidate.get('rank', '?')}")
            with col2:
                st.subheader(candidate.get('candidate_name', 'Unknown'))
            with col3:
                st.metric("Score", f"{candidate.get('weighted_total', 0)} / 100")
            with col4:
                st.markdown(f"**Recommendation:** <span style='color:{rec_color}; font-weight:bold;'>{rec}</span>", unsafe_allow_html=True)
            
            with st.expander("View Rubric Breakdown & Justification"):
                for field_name, label in RUBRIC_FIELDS:
                    score_block = candidate.get(field_name, {})
                    score = score_block.get('score', 'N/A')
                    justification = score_block.get('justification', 'No justification provided.')
                    st.markdown(f"**{label}:** {score}  \n_{justification}_")


def _display_human_override(candidates: list[dict]) -> None:
    """Render HR override controls."""
    st.header("3. Human Override")
    with st.container(border=True):
        selected_name = st.selectbox(
            "Select Candidate to Override",
            [c["candidate_name"] for c in candidates],
        )
        selected_candidate = next(
            c for c in candidates if c["candidate_name"] == selected_name
        )
        
        current_score = float(selected_candidate.get("updated_score", selected_candidate.get("weighted_total", 0)))
        
        updated_score = st.number_input(
            "New Score (0-100)",
            min_value=0.0,
            max_value=100.0,
            value=current_score,
            step=0.5,
        )
        override_reason = st.text_area("Override Reason (Required)")

        if st.button("Save Override", type="primary"):
            if not override_reason.strip():
                st.error("Override reason is required.")
                return
            try:
                OverrideRepository().save_override(
                    candidate_name=selected_candidate["candidate_name"],
                    original_score=float(selected_candidate["weighted_total"]),
                    updated_score=float(updated_score),
                    reason=override_reason,
                )
                selected_candidate["updated_score"] = float(updated_score)
                selected_candidate["override_reason"] = override_reason.strip()
                st.success(f"Override saved for {selected_name}.")
            except Exception as exc:
                st.error(f"Could not save override: {exc}")


def _display_pdf_generation(candidates: list[dict], custom_output_dir: str) -> None:
    """Render PDF report generation controls."""
    st.header("4. Export Report")
    with st.container(border=True):
        st.write("Generate a detailed PDF shortlist report.")
        
        if st.button("Generate & Save Report", type="primary"):
            with st.spinner("Generating report..."):
                try:
                    output_dir = DEFAULT_OUTPUT_DIR
                    if custom_output_dir and custom_output_dir.strip():
                        try:
                            custom_path = Path(custom_output_dir.strip())
                            custom_path.mkdir(parents=True, exist_ok=True)
                            output_dir = custom_path
                        except Exception as path_exc:
                            st.warning(f"Invalid custom path. Falling back to default outputs/. Error: {path_exc}")
                            output_dir.mkdir(parents=True, exist_ok=True)
                    else:
                        output_dir.mkdir(parents=True, exist_ok=True)

                    output_path = output_dir / f"shortlist_report_{uuid4().hex[:8]}.pdf"
                    actual_path = PDFReportGenerator().generate_report(
                        candidates,
                        str(output_path),
                    )
                    
                    with open(actual_path, "rb") as f:
                        pdf_bytes = f.read()
                    
                    st.success(f"PDF report successfully generated at: `{actual_path}`")
                    
                    st.download_button(
                        label="Download PDF Report",
                        data=pdf_bytes,
                        file_name=Path(actual_path).name,
                        mime="application/pdf",
                    )
                except Exception as exc:
                    st.error(f"Could not generate PDF report: {exc}")

if __name__ == "__main__":
    main()
