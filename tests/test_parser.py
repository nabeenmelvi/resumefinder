"""tests/test_parser.py"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import unittest
from parser.resume_parser import extract_contact_info, extract_skills, extract_experience_years, EMAIL_RE

SAMPLE_TEXT = """
John Doe
john.doe@example.com | +91 9876543210
linkedin.com/in/johndoe | github.com/johndoe

Skills
Python, SQL, Machine Learning, React

Experience
Software Engineer Intern, Acme Corp (2021 - 2023)
Developed and deployed a recommendation engine.
"""


class TestResumeParser(unittest.TestCase):
    def test_extract_contact_info(self):
        info = extract_contact_info(SAMPLE_TEXT)
        self.assertEqual(info["email"], "john.doe@example.com")
        self.assertIn("linkedin.com/in/johndoe", info["linkedin"])
        self.assertIn("github.com/johndoe", info["github"])

    def test_extract_skills_finds_known_vocab(self):
        sections = {"skills": "Python, SQL, Machine Learning, React"}
        skills = extract_skills(SAMPLE_TEXT, sections)
        self.assertIn("python", skills)
        self.assertIn("react", skills)

    def test_extract_experience_years_from_range(self):
        sections = {"experience": "Software Engineer Intern, Acme Corp (2021 - 2023)"}
        years = extract_experience_years(SAMPLE_TEXT, sections)
        self.assertGreaterEqual(years, 1.5)

    def test_email_regex(self):
        self.assertTrue(EMAIL_RE.search("contact me at test@domain.co"))
        self.assertIsNone(EMAIL_RE.search("no email here"))


if __name__ == "__main__":
    unittest.main()
