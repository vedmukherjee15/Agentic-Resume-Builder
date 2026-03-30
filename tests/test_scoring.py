from app.services.parsing import parse_jd_text, parse_resume_text
from app.services.scoring import score_resume_against_jd


def test_score_resume_against_jd_returns_reasonable_score():
    resume = parse_resume_text(
        """
        Vedaant Mukherjee
        SUMMARY
        Data analyst with Python and SQL.

        SKILLS
        Python, SQL, Tableau
        """
    )
    jd = parse_jd_text("Need a Data Analyst with Python, SQL, Tableau, and dashboarding.")
    score, report = score_resume_against_jd(resume, jd)
    assert score >= 50
    assert report.must_have_coverage_pct >= 50
