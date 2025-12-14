from __future__ import annotations

import os
from typing import Any

from helpers.common import db_str


try:
    import pyodbc  # type: ignore
except ImportError:  # pragma: no cover
    pyodbc = None


OLE_DB_ADR_STR: str = os.getenv("OLE_DB_ADR_STR", "***")


def _ensure_pyodbc() -> None:
    if pyodbc is None:
        raise RuntimeError(
            "pyodbc is required for OleDb/Access access but not installed. "
            "Add 'pyodbc' to requirements.txt and ensure a suitable ODBC driver is available."
        )


def ole_select_open_db(db_file_name: str, sql_str: str) -> list[dict[str, Any]]:
    _ensure_pyodbc()
    rows: list[dict[str, Any]] = []

    cn_str = f"{OLE_DB_ADR_STR}{db_file_name}"
    with pyodbc.connect(cn_str) as cn:  # type: ignore[call-arg]
        cur = cn.cursor()
        cur.execute(sql_str)
        cols = [d[0] for d in cur.description] if cur.description else []
        for r in cur.fetchall():
            rows.append({c: db_str(v) for c, v in zip(cols, r)})

    return rows


def ole_ins_up_del_db(db_file_name: str, sql_str: str) -> int:
    _ensure_pyodbc()

    cn_str = f"{OLE_DB_ADR_STR}{db_file_name}"
    with pyodbc.connect(cn_str) as cn:  # type: ignore[call-arg]
        cur = cn.cursor()
        cur.execute(sql_str)
        rowcount = cur.rowcount
        cn.commit()

    return rowcount


def ole_db_cnv(value: str, type_flag: int) -> str:
    if type_flag == 2:
        return value
    if type_flag == 3:
        return f"#{value}#"
    return f"'{value}'"
