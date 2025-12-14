from __future__ import annotations

import os
from typing import Any, Iterable, Mapping, Sequence


def _need_enclose_double_quotes(field: str) -> bool:
    return (
        '"' in field
        or "," in field
        or "\r" in field
        or "\n" in field
        or field.startswith(" ")
        or field.startswith("\t")
        or field.endswith(" ")
        or field.endswith("\t")
    )


def _enclose_double_quotes(field: str) -> str:
    # Escape inner quotes by doubling them, then wrap with quotes.
    if '"' in field:
        field = field.replace('"', '""')
    return f'"{field}"'


def _enclose_double_quotes_if_need(field: str) -> str:
    if _need_enclose_double_quotes(field):
        return _enclose_double_quotes(field)
    return field


def convert_rows_to_csv(
    rows: Sequence[Mapping[str, Any]] | Sequence[Sequence[Any]],
    csv_path: str,
    write_header: bool,
    *,
    encoding: str = "shift_jis",
    columns: Sequence[str] | None = None,
    newline: str = "\r\n",
) -> None:

    os.makedirs(os.path.dirname(csv_path) or ".", exist_ok=True)

    if not rows:
        # Still write header if requested and columns provided.
        if write_header and columns:
            with open(csv_path, "w", encoding=encoding, newline="") as f:
                f.write(
                    ",".join(_enclose_double_quotes_if_need(str(c)) for c in columns)
                )
                f.write(newline)
        else:
            # Create empty file
            with open(csv_path, "w", encoding=encoding, newline=""):
                pass
        return

    first = rows[0]

    if isinstance(first, Mapping):
        dict_rows = rows  # type: ignore[assignment]
        if columns is None:
            # Preserve insertion order from the first row.
            columns = list(first.keys())

        with open(csv_path, "w", encoding=encoding, newline="") as f:
            if write_header:
                f.write(
                    ",".join(_enclose_double_quotes_if_need(str(c)) for c in columns)
                )
                f.write(newline)

            for r in dict_rows:  # type: ignore[assignment]
                fields: list[str] = []
                for c in columns:
                    v = r.get(c)
                    s = "" if v is None else str(v)
                    fields.append(_enclose_double_quotes_if_need(s))
                f.write(",".join(fields))
                f.write(newline)
        return

    # Sequence[Sequence]
    seq_rows = rows  # type: ignore[assignment]
    with open(csv_path, "w", encoding=encoding, newline="") as f:
        if write_header and columns:
            f.write(",".join(_enclose_double_quotes_if_need(str(c)) for c in columns))
            f.write(newline)

        for r in seq_rows:
            fields: list[str] = []
            for v in r:
                s = "" if v is None else str(v)
                fields.append(_enclose_double_quotes_if_need(s))
            f.write(",".join(fields))
            f.write(newline)


# Backward-compatible alias name (close to VB naming)
convert_data_table_to_csv = convert_rows_to_csv
