from app.graph.builder import run_resume_agent


def test_run_resume_agent_generates_rewrite():
    state = run_resume_agent(
        resume_text="""
        Vedaant Mukherjee
        SUMMARY
        Data analyst with Python experience.

        SKILLS
        Python, Excel

        EXPERIENCE
        TresVista | Analyst
        - Worked on dashboards for clients
        """,
        jd_text="Looking for a Data Analyst with Python, SQL, dashboarding, and stakeholder management.",
        master_profile_docs=[
            "Built Tableau dashboards for client reporting and automated SQL data pulls for weekly reviews."
        ],
    )
    assert state["ats_score_before"] is not None
    assert state["rewritten_resume"] is not None
    assert state["validation_results"] is not None
