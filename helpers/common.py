from __future__ import annotations

import json
from typing import Any, Mapping


def db_str(value: Any) -> Any:
    if value is None:
        return ""
    return value


# ============================================================
# HTTP / query param helpers (Azure Functions-friendly)
#   - Intentionally does NOT import azure.functions
#   - Routes can wrap json_body(...) into func.HttpResponse
# ============================================================


def json_body(payload: dict) -> str:
    return json.dumps(payload, ensure_ascii=False)


def ora_literal(val: object) -> str:
    # Minimal Oracle string literal escaping: ' -> ''
    return "'" + str(val).replace("'", "''") + "'"


def get_int_param(
    params: Mapping[str, str],
    name: str,
    default: int,
    min_value: int | None = None,
    max_value: int | None = None,
) -> int:
    raw = params.get(name)
    if raw is None or raw == "":
        return default
    try:
        value = int(raw)
    except ValueError:
        raise ValueError(f"Invalid '{name}': must be integer")

    if min_value is not None and value < min_value:
        raise ValueError(f"Invalid '{name}': must be >= {min_value}")
    if max_value is not None and value > max_value:
        raise ValueError(f"Invalid '{name}': must be <= {max_value}")
    return value


def get_bool_param(params: Mapping[str, str], name: str, default: bool = False) -> bool:
    raw = params.get(name)
    if raw is None or raw == "":
        return default
    return raw.strip().lower() in ("1", "true", "yes", "y", "on")


def split_csv(raw: str) -> list[str]:
    # Split "a,b, c" -> ["a","b","c"] and drop empties
    return [p.strip() for p in raw.split(",") if p.strip()]


def select_columns(fields_raw: str | None, allowed: set[str]) -> str:
    if not fields_raw:
        return "*"

    fields = split_csv(fields_raw)
    if not fields:
        return "*"

    unknown = [f for f in fields if f not in allowed]
    if unknown:
        raise ValueError(f"Invalid fields: {unknown}")

    # Quote identifiers to safely support multibyte column names.
    return ", ".join([f'"{f}"' for f in fields])


def where_eq(
    params: Mapping[str, str], param_name: str, column_name: str
) -> str | None:
    val = params.get(param_name)
    if val is None or val == "":
        return None
    return f'"{column_name}" = {ora_literal(val)}'


def where_in(
    params: Mapping[str, str], param_name: str, column_name: str
) -> str | None:
    raw = params.get(param_name)
    if raw is None or raw == "":
        return None
    items = split_csv(raw)
    if not items:
        return None
    literals = ", ".join(ora_literal(v) for v in items)
    return f'"{column_name}" IN ({literals})'


def build_sql(
    table_name: str,
    select_columns: str,
    where_clauses: list[str],
    order_by: str,
    offset: int,
    limit: int,
) -> str:
    sql = f"SELECT {select_columns} FROM {table_name}"
    if where_clauses:
        sql += " WHERE " + " AND ".join(where_clauses)
    sql += f" ORDER BY {order_by}"

    # Pagination (Oracle 12c+)
    # - If offset > 0, require limit to avoid huge scans.
    if offset > 0 and limit <= 0:
        limit = 5000
    if limit > 0:
        sql += f" OFFSET {offset} ROWS FETCH NEXT {limit} ROWS ONLY"
    return sql


def build_count_sql(table_name: str, where_clauses: list[str]) -> str:
    sql = f"SELECT COUNT(1) AS TOTAL FROM {table_name}"
    if where_clauses:
        sql += " WHERE " + " AND ".join(where_clauses)
    return sql
