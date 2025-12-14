from __future__ import annotations

import os
from typing import Any

from helpers.common import db_str


try:
    import pyodbc  # type: ignore
except ImportError:  # pragma: no cover
    pyodbc = None


SRV_DB_ADR_STR: str = os.getenv("SRV_DB_ADR_STR", "***")


def _ensure_pyodbc() -> None:
    if pyodbc is None:
        raise RuntimeError(
            "pyodbc is required for SQL Server access but not installed. "
            "Add 'pyodbc' to requirements.txt and ensure an ODBC driver is available."
        )


def srv_select_open_db(sql_str: str) -> list[dict[str, Any]]:
    """VB: SrvSelectOpenDb - execute SELECT and return list[dict]."""
    _ensure_pyodbc()
    rows: list[dict[str, Any]] = []

    with pyodbc.connect(SRV_DB_ADR_STR) as cn:  # type: ignore[call-arg]
        cur = cn.cursor()
        cur.execute(sql_str)
        cols = [d[0] for d in cur.description] if cur.description else []
        for r in cur.fetchall():
            rows.append({c: db_str(v) for c, v in zip(cols, r)})

    return rows


def srv_ins_up_del_db(sql_str: str) -> int:
    """VB: SrvInsUpDelDb - execute non-query and return affected rows."""
    _ensure_pyodbc()

    with pyodbc.connect(SRV_DB_ADR_STR) as cn:  # type: ignore[call-arg]
        cur = cn.cursor()
        cur.execute(sql_str)
        rowcount = cur.rowcount
        cn.commit()

    return rowcount


def srv_db_cnv(value: str, type_flag: int) -> str:
    """VB: SrvDbCnv - convert to SQL literal (string concatenation style)."""
    if type_flag == 2:
        return value
    return f"'{value}'"
