import unittest

from csv_sheet_summary import SheetSummary, summarize_csv_bytes, summarize_csv_text


class SheetSummaryTests(unittest.TestCase):
    def test_counts_rectangular_csv(self) -> None:
        summary = summarize_csv_text("name,age\nAda,36\nGrace,40\n")

        self.assertEqual(SheetSummary(rows=3, columns=2), summary)
        self.assertEqual(6, summary.cells)

    def test_uses_widest_row_for_columns(self) -> None:
        summary = summarize_csv_text("a,b\n1,2,3\n4\n")

        self.assertEqual(3, summary.rows)
        self.assertEqual(3, summary.columns)
        self.assertEqual(9, summary.cells)

    def test_empty_csv_has_zero_cells(self) -> None:
        summary = summarize_csv_text("")

        self.assertEqual(0, summary.rows)
        self.assertEqual(0, summary.columns)
        self.assertEqual(0, summary.cells)

    def test_handles_quoted_newlines(self) -> None:
        summary = summarize_csv_text('name,note\nAda,"line one\nline two"\n')

        self.assertEqual(2, summary.rows)
        self.assertEqual(2, summary.columns)
        self.assertEqual(4, summary.cells)

    def test_decodes_utf8_bom_uploads(self) -> None:
        summary = summarize_csv_bytes("\ufeffa,b\n1,2\n".encode("utf-8"))

        self.assertEqual(SheetSummary(rows=2, columns=2), summary)

    def test_rejects_non_utf8_uploads(self) -> None:
        with self.assertRaisesRegex(ValueError, "UTF-8"):
            summarize_csv_bytes(b"\xff\xfe\x00")


if __name__ == "__main__":
    unittest.main()
