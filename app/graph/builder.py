try:
    from langgraph.graph import END, START, StateGraph
except ModuleNotFoundError:  # pragma: no cover
    END = "__end__"
    START = "__start__"
    StateGraph = None

from app.graph.edges import (
    route_after_claim_validation,
    route_after_evidence_check,
    route_after_review_gate,
)
from app.graph.nodes import (
    ats_rescore,
    build_rewrite_plan,
    claim_validation,
    diff_generator,
    evidence_sufficiency_check,
    export_resume,
    gap_analysis,
    human_review_gate,
    ingest_inputs,
    parse_jd,
    parse_resume,
    retrieve_supporting_evidence,
    rewrite_resume_sections,
    score_current_resume,
)
from app.graph.state import ResumeAgentState, RewriteMode, build_initial_state


class _FallbackCompiledGraph:
    """Sequential fallback so the starter project runs before LangGraph is installed."""

    def invoke(self, initial_state: ResumeAgentState) -> ResumeAgentState:
        state = dict(initial_state)
        for node in (
            ingest_inputs,
            parse_resume,
            parse_jd,
            score_current_resume,
            gap_analysis,
            retrieve_supporting_evidence,
            evidence_sufficiency_check,
        ):
            state.update(node(state))

        if route_after_evidence_check(state) == "human_review_gate":
            state.update(human_review_gate(state))
            if route_after_review_gate(state) == "export_resume":
                state.update(export_resume(state))
            return ResumeAgentState(**state)

        state.update(build_rewrite_plan(state))
        state.update(rewrite_resume_sections(state))

        while True:
            state.update(claim_validation(state))
            next_step = route_after_claim_validation(state)
            if next_step == "rewrite_resume_sections":
                state.update(rewrite_resume_sections(state))
                continue
            if next_step == "human_review_gate":
                break
            state.update(ats_rescore(state))
            state.update(diff_generator(state))
            break

        state.update(human_review_gate(state))
        if route_after_review_gate(state) == "export_resume":
            state.update(export_resume(state))
        return ResumeAgentState(**state)


def build_resume_agent_graph():
    if StateGraph is None:
        return _FallbackCompiledGraph()

    graph = StateGraph(ResumeAgentState)
    graph.add_node("ingest_inputs", ingest_inputs)
    graph.add_node("parse_resume", parse_resume)
    graph.add_node("parse_jd", parse_jd)
    graph.add_node("score_current_resume", score_current_resume)
    graph.add_node("gap_analysis", gap_analysis)
    graph.add_node("retrieve_supporting_evidence", retrieve_supporting_evidence)
    graph.add_node("evidence_sufficiency_check", evidence_sufficiency_check)
    graph.add_node("build_rewrite_plan", build_rewrite_plan)
    graph.add_node("rewrite_resume_sections", rewrite_resume_sections)
    graph.add_node("claim_validation", claim_validation)
    graph.add_node("ats_rescore", ats_rescore)
    graph.add_node("diff_generator", diff_generator)
    graph.add_node("human_review_gate", human_review_gate)
    graph.add_node("export_resume", export_resume)

    graph.add_edge(START, "ingest_inputs")
    graph.add_edge("ingest_inputs", "parse_resume")
    graph.add_edge("parse_resume", "parse_jd")
    graph.add_edge("parse_jd", "score_current_resume")
    graph.add_edge("score_current_resume", "gap_analysis")
    graph.add_edge("gap_analysis", "retrieve_supporting_evidence")
    graph.add_edge("retrieve_supporting_evidence", "evidence_sufficiency_check")
    graph.add_conditional_edges(
        "evidence_sufficiency_check",
        route_after_evidence_check,
        {
            "build_rewrite_plan": "build_rewrite_plan",
            "human_review_gate": "human_review_gate",
        },
    )
    graph.add_edge("build_rewrite_plan", "rewrite_resume_sections")
    graph.add_edge("rewrite_resume_sections", "claim_validation")
    graph.add_conditional_edges(
        "claim_validation",
        route_after_claim_validation,
        {
            "ats_rescore": "ats_rescore",
            "rewrite_resume_sections": "rewrite_resume_sections",
            "human_review_gate": "human_review_gate",
        },
    )
    graph.add_edge("ats_rescore", "diff_generator")
    graph.add_edge("diff_generator", "human_review_gate")
    graph.add_conditional_edges(
        "human_review_gate",
        route_after_review_gate,
        {
            "export_resume": "export_resume",
            "end": END,
        },
    )
    graph.add_edge("export_resume", END)
    return graph.compile()


def run_resume_agent(
    *,
    resume_text: str,
    jd_text: str,
    master_profile_docs: list[str] | None = None,
    rewrite_mode: RewriteMode = "balanced",
    manual_review: bool = False,
) -> ResumeAgentState:
    graph = build_resume_agent_graph()
    initial_state = build_initial_state(
        resume_text=resume_text,
        jd_text=jd_text,
        master_profile_docs=master_profile_docs,
        rewrite_mode=rewrite_mode,
        manual_review=manual_review,
    )
    return graph.invoke(initial_state)
