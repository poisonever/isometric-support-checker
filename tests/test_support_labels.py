"""Focused tests for support-label matching and export review flags."""
import io
import unittest
from openpyxl import load_workbook
from support_labels import find_support_labels, make_excel, verification_status
class SupportLabelTests(unittest.TestCase):
    def test_matches_common_labels_and_normalizes_spacing(self):
        text = "Supports: NC480.537, NB600.512C, NC 480.537 and NB 600-512C"
        self.assertEqual(find_support_labels(text), ["NC480.537", "NB600.512C", "NC480.537", "NB600.512C"])
    def test_ignores_non_support_or_malformed_labels(self):
        self.assertEqual(find_support_labels("NC48.537, XX480.537, NB600.51C, pipe 600.512"), [])
    def test_duplicate_label_occurrences_are_preserved(self):
        self.assertEqual(find_support_labels("NC480.537 NC480.537"), ["NC480.537", "NC480.537"])
    def test_missing_pipe_or_confirmation_stays_pending(self):
        self.assertEqual(verification_status({"支架编号": "NC480.537", "管线归属": "", "核对完成": True}), "待人工核对")
        self.assertEqual(verification_status({"支架编号": "NC480.537", "管线归属": "L-101", "核对完成": False}), "待人工核对")
    def test_excel_has_one_row_per_record_and_pending_marker(self):
        rows = [
            {"图号": "BZS", "页码": 1, "支架编号": "NC480.537", "管线归属": "L-101", "核对完成": True},
            {"图号": "BZS", "页码": 1, "支架编号": "NB600.512C", "管线归属": "", "核对完成": False},
        ]
        workbook = load_workbook(io.BytesIO(make_excel(rows)), read_only=True)
        sheet = workbook["支吊架清单"]
        self.assertEqual(sheet.max_row, 3)
        self.assertEqual(sheet.cell(2, 7).value, "已核对")
        self.assertEqual(sheet.cell(3, 7).value, "待人工核对")
if __name__ == "__main__":
    unittest.main()