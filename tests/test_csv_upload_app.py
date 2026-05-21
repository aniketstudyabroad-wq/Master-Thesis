import unittest

from csv_upload_app import parse_csv_upload, render_error, render_summary
from csv_sheet_summary import SheetSummary


def multipart_body(content: bytes, filename: str = "sample.csv") -> tuple[str, bytes]:
    boundary = "----test-boundary"
    body = (
        f"--{boundary}\r\n"
        'Content-Disposition: form-data; name="csv_file"; '
        f'filename="{filename}"\r\n'
        "Content-Type: text/csv\r\n"
        "\r\n"
    ).encode("utf-8")
    body += content
    body += f"\r\n--{boundary}--\r\n".encode("utf-8")
    return f"multipart/form-data; boundary={boundary}", body


class CsvUploadAppTests(unittest.TestCase):
    def test_parse_csv_upload_extracts_filename_and_payload(self) -> None:
        content_type, body = multipart_body(b"a,b\n1,2\n", "sizes.csv")

        filename, payload = parse_csv_upload(content_type, body)

        self.assertEqual("sizes.csv", filename)
        self.assertEqual(b"a,b\n1,2\n", payload)

    def test_parse_csv_upload_allows_empty_files(self) -> None:
        content_type, body = multipart_body(b"", "empty.csv")

        filename, payload = parse_csv_upload(content_type, body)

        self.assertEqual("empty.csv", filename)
        self.assertEqual(b"", payload)

    def test_parse_csv_upload_requires_multipart_form(self) -> None:
        with self.assertRaisesRegex(ValueError, "multipart/form-data"):
            parse_csv_upload("text/plain", b"a,b\n")

    def test_parse_csv_upload_requires_file_field(self) -> None:
        boundary = "----test-boundary"
        body = (
            f"--{boundary}\r\n"
            'Content-Disposition: form-data; name="other"\r\n'
            "\r\n"
            "value\r\n"
            f"--{boundary}--\r\n"
        ).encode("utf-8")

        with self.assertRaisesRegex(ValueError, "Missing CSV"):
            parse_csv_upload(f"multipart/form-data; boundary={boundary}", body)

    def test_render_summary_includes_counts(self) -> None:
        page = render_summary(SheetSummary(rows=4, columns=5), "upload.csv")

        self.assertIn(b"Rows</dt><dd>4", page)
        self.assertIn(b"Columns</dt><dd>5", page)
        self.assertIn(b"Total cells</dt><dd>20", page)
        self.assertIn(b"upload.csv", page)

    def test_render_error_escapes_message(self) -> None:
        page = render_error("<bad>")

        self.assertIn(b"&lt;bad&gt;", page)
        self.assertNotIn(b"<bad>", page)


if __name__ == "__main__":
    unittest.main()
