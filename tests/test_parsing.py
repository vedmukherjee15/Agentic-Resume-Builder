from app.services.parsing import parse_jd_text, parse_resume_text


def test_parse_resume_text_extracts_core_sections():
    text = """
    Vedaant Mukherjee

    SUMMARY
    Data analyst with Python and SQL experience.

    SKILLS
    Python, SQL, Tableau

    EXPERIENCE
    TresVista | Data Analyst
    - Built 3 dashboards for portfolio reviews
    - Worked on client reporting
    """
    parsed = parse_resume_text(text)
    assert parsed.name == "Vedaant Mukherjee"
    assert parsed.summary == "Data analyst with Python and SQL experience."
    assert parsed.skills == ["Python", "SQL", "Tableau"]
    assert parsed.experience[0].company == "TresVista"
    assert len(parsed.experience[0].bullets) == 2


def test_parse_jd_text_extracts_keywords():
    jd = "Hiring a Data Analyst with SQL, Python, dashboarding, and stakeholder management skills."
    parsed = parse_jd_text(jd)
    assert parsed.title == "Data Analyst"
    assert "SQL" in parsed.must_have_skills
    assert "Python" in parsed.must_have_skills
