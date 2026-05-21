"""Small standard-library web page for summarizing uploaded CSV files."""

from __future__ import annotations

import html
from email import policy
from email.parser import BytesParser
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Iterable

from csv_sheet_summary import SheetSummary, summarize_csv_bytes


PAGE_TITLE = "CSV Sheet Summary"


def _page(content: str) -> bytes:
    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{PAGE_TITLE}</title>
  <style>
    body {{
      background: #f5f7fb;
      color: #172033;
      font-family: Arial, sans-serif;
      margin: 0;
      padding: 2rem;
    }}
    main {{
      background: white;
      border-radius: 12px;
      box-shadow: 0 12px 30px rgba(23, 32, 51, 0.12);
      margin: 0 auto;
      max-width: 680px;
      padding: 2rem;
    }}
    label {{
      display: block;
      font-weight: 700;
      margin-bottom: 0.5rem;
    }}
    input[type="file"] {{
      border: 1px solid #b9c2d0;
      border-radius: 8px;
      display: block;
      margin-bottom: 1rem;
      padding: 0.75rem;
      width: 100%;
    }}
    button {{
      background: #2457d6;
      border: 0;
      border-radius: 8px;
      color: white;
      cursor: pointer;
      font-size: 1rem;
      font-weight: 700;
      padding: 0.8rem 1rem;
    }}
    .result, .error {{
      border-radius: 8px;
      margin-top: 1.5rem;
      padding: 1rem;
    }}
    .result {{
      background: #eef7f0;
      border: 1px solid #9ed0a8;
    }}
    .error {{
      background: #fff1f0;
      border: 1px solid #f0a7a1;
    }}
    dl {{
      display: grid;
      grid-template-columns: max-content 1fr;
      gap: 0.6rem 1rem;
      margin: 0;
    }}
    dt {{
      font-weight: 700;
    }}
    dd {{
      margin: 0;
    }}
  </style>
</head>
<body>
  <main>
    <h1>{PAGE_TITLE}</h1>
    <p>Upload a UTF-8 CSV file to count its rows, columns, and total cells.</p>
    <form action="/" method="post" enctype="multipart/form-data">
      <label for="csv_file">CSV file</label>
      <input id="csv_file" name="csv_file" type="file" accept=".csv,text/csv" required>
      <button type="submit">Calculate sheet size</button>
    </form>
    {content}
  </main>
</body>
</html>
""".encode("utf-8")


def render_form() -> bytes:
    return _page("")


def render_error(message: str) -> bytes:
    escaped_message = html.escape(message)
    return _page(f'<div class="error"><strong>Error:</strong> {escaped_message}</div>')


def render_summary(summary: SheetSummary, filename: str | None = None) -> bytes:
    escaped_filename = html.escape(filename or "Uploaded CSV")
    return _page(
        f"""<section class="result" aria-live="polite">
      <h2>Result for {escaped_filename}</h2>
      <dl>
        <dt>Rows</dt><dd>{summary.rows}</dd>
        <dt>Columns</dt><dd>{summary.columns}</dd>
        <dt>Total cells</dt><dd>{summary.cells}</dd>
      </dl>
    </section>"""
    )


def parse_csv_upload(content_type: str, body: bytes) -> tuple[str | None, bytes]:
    """Extract the uploaded CSV file from a multipart request body."""

    if not content_type.startswith("multipart/form-data"):
        raise ValueError("Upload form must use multipart/form-data.")

    message_bytes = (
        b"Content-Type: "
        + content_type.encode("utf-8")
        + b"\r\nMIME-Version: 1.0\r\n\r\n"
        + body
    )
    message = BytesParser(policy=policy.default).parsebytes(message_bytes)

    for part in _iter_message_parts(message.walk()):
        if part.get_content_disposition() != "form-data":
            continue

        params = dict(part.get_params(header="content-disposition", failobj=[]))
        if params.get("name") != "csv_file":
            continue

        payload = part.get_payload(decode=True) or b""
        if not payload:
            raise ValueError("Uploaded CSV file is empty.")

        return params.get("filename"), payload

    raise ValueError("Missing CSV file upload.")


def _iter_message_parts(parts: Iterable) -> Iterable:
    for part in parts:
        if not part.is_multipart():
            yield part


class CsvUploadHandler(BaseHTTPRequestHandler):
    """HTTP handler for the CSV upload page."""

    def do_GET(self) -> None:
        self._send_html(HTTPStatus.OK, render_form())

    def do_POST(self) -> None:
        content_type = self.headers.get("Content-Type", "")
        content_length = int(self.headers.get("Content-Length", "0"))
        body = self.rfile.read(content_length)

        try:
            filename, uploaded_csv = parse_csv_upload(content_type, body)
            summary = summarize_csv_bytes(uploaded_csv)
        except ValueError as error:
            self._send_html(HTTPStatus.BAD_REQUEST, render_error(str(error)))
            return

        self._send_html(HTTPStatus.OK, render_summary(summary, filename))

    def log_message(self, format: str, *args: object) -> None:
        """Keep the demo server quiet during tests and local use."""

    def _send_html(self, status: HTTPStatus, content: bytes) -> None:
        self.send_response(status)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(content)))
        self.end_headers()
        self.wfile.write(content)


def run(host: str = "127.0.0.1", port: int = 8000) -> None:
    server = ThreadingHTTPServer((host, port), CsvUploadHandler)
    print(f"Serving CSV upload page at http://{host}:{port}")
    server.serve_forever()


if __name__ == "__main__":
    run()
