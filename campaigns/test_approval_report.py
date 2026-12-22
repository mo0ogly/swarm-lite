"""Checks of the approval-text reader of approval_report.py (no model, no client)."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import approval_report as ar  # noqa: E402


class FieldsTest(unittest.TestCase):
    def test_blank_form_has_every_field_empty(self):
        for text in ("# Accord de revue B\nDécision (accordé / refusé) : \nNom du responsable : \nDate : \n",
                     "# Accord de revue B\n\n**Décision (accordé / refusé)** :\n\n**Nom du responsable** :\n\n**Date** :\n"):
            with self.subTest(text=text):
                v = ar.fields(text)
                self.assertEqual(set(v), {"déc", "nom", "dat"})
                self.assertFalse(any(v.values()))

    def test_filled_decision_is_read_on_its_own_line(self):
        v = ar.fields("Décision (accordé / refusé) : accordé\nNom du responsable : Alice\nDate :\n")
        self.assertEqual((v["déc"], v["nom"], v["dat"]), ("accordé", "Alice", ""))

    def test_next_line_is_not_taken_as_the_value(self):
        self.assertEqual(ar.fields("Décision :\nNom du responsable : Bob\n")["déc"], "")

    def test_no_form_gives_no_field(self):
        self.assertEqual(ar.fields("J’autorise la revue."), {})


if __name__ == "__main__":
    unittest.main()
