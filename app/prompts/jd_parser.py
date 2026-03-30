JD_PARSER_PROMPT = """
Extract a structured hiring profile from the job description.

Return:
- title
- must_have_skills
- preferred_skills
- responsibilities
- keywords
- seniority

Preserve only items explicitly grounded in the job description.
""".strip()
