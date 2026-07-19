"""tests/test_auth.py"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import unittest
from utils import auth


class TestAuth(unittest.TestCase):
    def test_hash_and_verify_roundtrip(self):
        pw_hash, salt = auth.hash_new_password("MyPass123")
        self.assertTrue(auth.verify_password("MyPass123", pw_hash, salt))
        self.assertFalse(auth.verify_password("WrongPass", pw_hash, salt))

    def test_password_strength_rejects_short(self):
        valid, msg = auth.validate_password_strength("abc1")
        self.assertFalse(valid)

    def test_password_strength_rejects_no_digit(self):
        valid, msg = auth.validate_password_strength("abcdefgh")
        self.assertFalse(valid)

    def test_password_strength_accepts_valid(self):
        valid, msg = auth.validate_password_strength("abcdefg1")
        self.assertTrue(valid)


if __name__ == "__main__":
    unittest.main()
