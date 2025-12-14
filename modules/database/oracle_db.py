import os

try:
    import oracledb  # type: ignore
except ImportError:  # pragma: no cover - optional dependency
    oracledb = None

from typing import Any
from helpers.common import db_str

ORA_DB_ADR_STR: str = os.getenv("ORA_DB_ADR_STR", "***")


def _ensure_oracledb() -> None:
    if oracledb is None:
        raise RuntimeError(
            "oracledb (python-oracledb) is required but not installed. "
            "Add 'oracledb' to requirements.txt for your Azure Function."
        )


def ora_select_open_db(sql_str: str) -> list[dict[str, Any]]:
    _ensure_oracledb()
    rows: list[dict[str, Any]] = []

    with oracledb.connect(ORA_DB_ADR_STR) as cn:  # type: ignore[call-arg]
        with cn.cursor() as cur:
            cur.execute(sql_str)
            columns = [d[0] for d in cur.description] if cur.description else []
            for row in cur:
                rows.append({col: db_str(val) for col, val in zip(columns, row)})

    return rows


def ora_ins_up_del_db(sql_str: str) -> int:
    _ensure_oracledb()

    with oracledb.connect(ORA_DB_ADR_STR) as cn:  # type: ignore[call-arg]
        with cn.cursor() as cur:
            cur.execute(sql_str)
            rowcount = cur.rowcount
        cn.commit()

    return rowcount


def ora_db_cnv(value: str, type_flag: int) -> str:
    if type_flag == 2:
        return value
    return f"'{value}'"


def run_bkup_table(bkup_tml_nm: str) -> None:
    _ensure_oracledb()

    if len(bkup_tml_nm) > 25:
        tbl_nm = bkup_tml_nm[:25]
    else:
        tbl_nm = bkup_tml_nm

    backup_table_name = f"BKUP_{tbl_nm}"

    with oracledb.connect(ORA_DB_ADR_STR) as cn:  # type: ignore[call-arg]
        with cn.cursor() as cur:
            # Check existence
            cur.execute(
                "SELECT COUNT(*) AS CHKCNT FROM USER_TABLES "
                "WHERE table_name = :tbl_name",
                tbl_name=backup_table_name.upper(),
            )
            (csv_chk_cnt,) = cur.fetchone()

            # Drop if exists
            if csv_chk_cnt != 0:
                cur.execute(f"DROP TABLE {backup_table_name}")

            # Create backup table from template
            cur.execute(
                f"CREATE TABLE {backup_table_name} AS SELECT * FROM {bkup_tml_nm}"
            )

        cn.commit()
