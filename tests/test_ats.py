"""tests/test_ats.py"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import unittest
from ats.matching_engine import compute_ats_score, _score_to_status
from ats.duplicate_detector import find_exact_duplicate, find_near_duplicate


class TestATSMatching(unittest.TestCase):
    def setUp(self):
        self.resume = {
            "raw_text": "Experienced Python developer with machine learning and SQL skills.",
            "skills": ["python", "sql", "machine learning"],
            "education": ["B.Tech in Computer Science"],
            "experience_years": 3.0,
            "projects": ["Built a recommendation engine using Python"],
            "certifications": ["Python Certification"],
        }
        self.jd = {
            "raw_text": "Looking for a Python developer with SQL and machine learning experience.",
            "required_skills": ["python", "sql", "machine learning"],
            "required_education": "b.tech",
            "required_experience": 2.0,
            "keywords": ["python", "sql", "developer"],
        }

    def test_perfect_match_scores_high(self):
        result = compute_ats_score(self.resume, self.jd)
        self.assertGreaterEqual(result["final_score"], 70)
        self.assertEqual(result["status"], "shortlisted")

    def test_missing_skills_detected(self):
        jd = dict(self.jd)
        jd["required_skills"] = ["python", "sql", "machine learning", "aws", "docker"]
        result = compute_ats_score(self.resume, jd)
        self.assertIn("aws", result["missing_skills"])
        self.assertIn("docker", result["missing_skills"])

    def test_score_to_status_bands(self):
        self.assertEqual(_score_to_status(80), "shortlisted")
        self.assertEqual(_score_to_status(60), "review")
        self.assertEqual(_score_to_status(20), "rejected")


class TestDuplicateDetection(unittest.TestCase):
    def test_exact_duplicate_found(self):
        existing = {1: "hash_a", 2: "hash_b"}
        self.assertEqual(find_exact_duplicate("hash_b", existing), 2)
        self.assertIsNone(find_exact_duplicate("hash_c", existing))

    def test_near_duplicate_found(self):
        existing_texts = {
            1: "Python developer with strong SQL and machine learning experience.",
            2: "Completely unrelated marketing resume about social media campaigns.",
        }
        new_text = "Python developer with strong SQL and machine learning skills."
        dup_id, score = find_near_duplicate(new_text, existing_texts, threshold=0.5)
        self.assertEqual(dup_id, 1)


if __name__ == "__main__":
    unittest.main()
