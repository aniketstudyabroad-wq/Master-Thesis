"""CSV row, column, and cell counting helpers."""

from __future__ import annotations

import csv
import io
from dataclasses import dataclass


@dataclass(frozen=True)
class SheetSummary:
    """Summary statistics for an uploaded CSV sheet."""

    rows: int
    columns: int

    @property
    def cells(self) -> int:
        return self.rows * self.columns


def summarize_csv_text(csv_text: str) -> SheetSummary:
    """Return row, column, and cell counts for CSV text.

    The column count is the widest row in the file so ragged CSV files still
    report all columns that are present in the uploaded sheet.
    """

    reader = csv.reader(io.StringIO(csv_text, newline=""))
    row_count = 0
    column_count = 0

    for row in reader:
        row_count += 1
        column_count = max(column_count, len(row))

    return SheetSummary(rows=row_count, columns=column_count)


def summarize_csv_bytes(csv_bytes: bytes) -> SheetSummary:
    """Decode uploaded CSV bytes and return row, column, and cell counts."""

    try:
        csv_text = csv_bytes.decode("utf-8-sig")
    except UnicodeDecodeError as error:
        raise ValueError("Uploaded CSV must be encoded as UTF-8.") from error

    return summarize_csv_text(csv_text)
