import json

import streamlit as st

from app.graph.builder import run_resume_agent


st.set_page_config(page_title="JD-Aware Resume Builder", layout="wide")
st.title("JD-Aware Agentic Resume Builder")
st.caption("Portfolio demo for a LangGraph + RAG + MCP-inspired resume optimization workflow.")

left, right = st.columns(2)

with left:
    resume_text = st.text_area(
        "Current Resume",
        height=320,
        placeholder="Paste your current resume text here...",
    )
    master_profile = st.text_area(
        "Master Profile / Achievement Notes",
        height=220,
        placeholder="Paste career evidence, project notes, quantified wins, or past resume bullets...",
    )

with right:
    jd_text = st.text_area(
        "Target Job Description",
        height=320,
        placeholder="Paste the target JD here...",
    )
    rewrite_mode = st.selectbox("Rewrite Mode", ["conservative", "balanced", "aggressive"], index=1)
    manual_review = st.checkbox("Force manual review before export", value=False)

if st.button("Run Agent", type="primary", use_container_width=True):
    if not resume_text.strip() or not jd_text.strip():
        st.error("Resume text and job description are both required.")
    else:
        state = run_resume_agent(
            resume_text=resume_text,
            jd_text=jd_text,
            master_profile_docs=[master_profile] if master_profile.strip() else [],
            rewrite_mode=rewrite_mode,
            manual_review=manual_review,
        )

        score_left, score_right, score_delta = st.columns(3)
        score_left.metric("ATS Score Before", state.get("ats_score_before") or 0)
        score_right.metric("ATS Score After", state.get("ats_score_after") or 0)
        delta = (state.get("ats_score_after") or 0) - (state.get("ats_score_before") or 0)
        score_delta.metric("Delta", delta)

        st.subheader("Rewritten Resume")
        st.code(state.get("rewritten_resume") or "No rewrite produced.", language="markdown")

        st.subheader("Diffs")
        if state.get("diffs"):
            for diff in state["diffs"]:
                st.markdown(f"**Section:** {diff.section}")
                st.markdown(f"- Original: {diff.original}")
                st.markdown(f"- Updated: {diff.updated}")
                st.markdown(f"- Reason: {diff.reason}")
        else:
            st.info("No diffs were generated.")

        st.subheader("Validation")
        st.json(
            json.loads(
                state["validation_results"].model_dump_json()
                if state.get("validation_results")
                else json.dumps({"passed": True, "issues": []})
            )
        )

        st.subheader("Output")
        st.write(f"Review required: `{state.get('review_required', False)}`")
        st.write(f"Export path: `{state.get('final_output_path')}`")
