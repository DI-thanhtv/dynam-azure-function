import azure.functions as func
from modules.database.oracle_db import ora_select_open_db
from helpers.common import (
    build_count_sql,
    build_sql,
    get_bool_param,
    get_int_param,
    json_body,
    ora_literal,
    select_columns,
    where_eq,
    where_in,
)


app = func.FunctionApp()

# input: company_id, user_id, password
# sql: select KAI_CD, TANTO_CD, TANTO_NM  FROM JO0400TANM
# output: set global var my_user_nm = TANTO_NM, g_kai_cd = company_id


@app.route(route="login", methods=["POST"], auth_level=func.AuthLevel.ANONYMOUS)
def login_user(req: func.HttpRequest) -> func.HttpResponse:
    try:
        # input: company_id, user_id, password
        # Accept JSON body (preferred) or query-string params as fallback.
        try:
            body = req.get_json()
        except ValueError:
            body = {}

        company_id = body.get("company_id") if isinstance(body, dict) else None
        user_id = body.get("user_id") if isinstance(body, dict) else None
        password = body.get("password") if isinstance(body, dict) else None

        if not company_id or not user_id or not password:
            return func.HttpResponse(
                json_body(
                    {
                        "ok": False,
                        "error": "Bad request: required fields: company_id, user_id, password",
                    },
                ),
                mimetype="application/json",
                status_code=400,
            )

        # get sql from storage?
        sql = (
            "SELECT KAI_CD, TANTO_CD, TANTO_NM "
            "FROM JO0400TANM "
            f"WHERE KAI_CD = {ora_literal(company_id)} "
            f"AND TANTO_CD = {ora_literal(user_id)}"
        )

        rows = ora_select_open_db(sql)
        if not rows:
            return func.HttpResponse(
                json_body({"ok": False, "error": "Invalid credentials"}),
                mimetype="application/json",
                status_code=401,
            )

        user = rows[0]
        return func.HttpResponse(
            json_body(
                {
                    "ok": True,
                    "g_kai_cd": company_id,
                    "my_user_nm": user.get("TANTO_NM", ""),
                },
            ),
            mimetype="application/json",
            status_code=200,
        )

    except Exception as ex:
        return func.HttpResponse(
            json_body({"error": str(ex)}),
            mimetype="application/json",
            status_code=500,
        )


# Store (TD_MST_STORE)


_STORE_ALLOWED_FIELDS: set[str] = {
    "会社コード",
    "シリアルコード",
    "店舗コード",
    "店舗コード数値",
    "店舗コード統合管理",
    "店舗名",
    "部門名称",
    "部門略称",
    "ゾーン",
    "ゾーン名称",
    "都道府県コード",
    "都道府県",
    "店舗区分",
    "営業部コード",
    "営業部名",
}

# form menu


@app.route(route="mst/store", methods=["GET"], auth_level=func.AuthLevel.ANONYMOUS)
def mst_store(req: func.HttpRequest) -> func.HttpResponse:
    """
    Load store master rows from Oracle table TD_MST_STORE.

    Query params (safe):
      - company_code -> 会社コード
      - serial_code  -> シリアルコード
      - store_code   -> 店舗コード
      - store_codes  -> 店舗コード IN (...), CSV
      - zone         -> ゾーン
      - pref_code    -> 都道府県コード
      - store_kbn    -> 店舗区分
      - sales_dept_code -> 営業部コード
      - fields       -> CSV of allowed column names (default: *)
      - limit        -> int (0 = no limit), max 50000
      - offset       -> int, default 0
      - include_total -> bool (1/true) to also return TOTAL count
    """
    try:
        params = req.params
        select_cols = select_columns(params.get("fields"), _STORE_ALLOWED_FIELDS)
        limit = get_int_param(params, "limit", default=0, min_value=0, max_value=50000)
        offset = get_int_param(
            params, "offset", default=0, min_value=0, max_value=10_000_000
        )
        include_total = get_bool_param(params, "include_total", default=False)

        where_clauses: list[str] = []
        for clause in (
            where_eq(params, "company_code", "会社コード"),
            where_eq(params, "serial_code", "シリアルコード"),
            where_eq(params, "store_code", "店舗コード"),
            where_in(params, "store_codes", "店舗コード"),
            where_eq(params, "zone", "ゾーン"),
            where_eq(params, "pref_code", "都道府県コード"),
            where_eq(params, "store_kbn", "店舗区分"),
            where_eq(params, "sales_dept_code", "営業部コード"),
        ):
            if clause:
                where_clauses.append(clause)

        sql = build_sql(
            table_name="TD_MST_STORE",
            select_columns=select_cols,
            where_clauses=where_clauses,
            order_by='"店舗コード" ASC',
            offset=offset,
            limit=limit,
        )
        items = ora_select_open_db(sql)

        payload: dict = {
            "ok": True,
            "table": "TD_MST_STORE",
            "count": len(items),
            "items": items,
        }

        if include_total:
            total_sql = build_count_sql("TD_MST_STORE", where_clauses)
            total_rows = ora_select_open_db(total_sql)
            payload["total"] = int(total_rows[0].get("TOTAL", 0)) if total_rows else 0

        return func.HttpResponse(
            json_body(payload),
            mimetype="application/json",
            status_code=200,
        )

    except ValueError as ve:
        return func.HttpResponse(
            json_body({"ok": False, "error": str(ve)}),
            mimetype="application/json",
            status_code=400,
        )
    except Exception as ex:
        return func.HttpResponse(
            json_body({"ok": False, "error": str(ex)}),
            mimetype="application/json",
            status_code=500,
        )


# Machine (TD_MST_MCN)

_MCN_ALLOWED_FIELDS: set[str] = {
    "機種コード",
    "HC機種コード",
    "機種名称",
    "PS区分",
    "PS名称",
    "メーカコード",
    "メーカ名称",
    "メーカ略称",
    "PBフラグ",
    "機種タイプＣ名称",
    "最短導入日",
    "発売日",
    "グループ機種コード",
    "機種タイプＡ名称",
    "機種タイプＢ名称",
    "機種タイプＦ名称",
}


# form menu
@app.route(route="mst/machine", methods=["GET"], auth_level=func.AuthLevel.ANONYMOUS)
def mst_machine(req: func.HttpRequest) -> func.HttpResponse:
    """
    Load machine master rows from Oracle table TD_MST_MCN.

    Query params (safe):
      - machine_code  -> 機種コード
      - machine_codes -> 機種コード IN (...), CSV
      - hc_machine_code -> HC機種コード
      - ps_kbn        -> PS区分
      - maker_code    -> メーカコード
      - pb_flag       -> PBフラグ
      - group_machine_code -> グループ機種コード
      - fields        -> CSV of allowed column names (default: *)
      - limit         -> int (0 = no limit), max 50000
      - offset        -> int, default 0
      - include_total -> bool (1/true) to also return TOTAL count
    """
    try:
        params = req.params
        select_cols = select_columns(params.get("fields"), _MCN_ALLOWED_FIELDS)
        limit = get_int_param(params, "limit", default=0, min_value=0, max_value=50000)
        offset = get_int_param(
            params, "offset", default=0, min_value=0, max_value=10_000_000
        )
        include_total = get_bool_param(params, "include_total", default=False)

        where_clauses: list[str] = []
        for clause in (
            where_eq(params, "machine_code", "機種コード"),
            where_in(params, "machine_codes", "機種コード"),
            where_eq(params, "hc_machine_code", "HC機種コード"),
            where_eq(params, "ps_kbn", "PS区分"),
            where_eq(params, "maker_code", "メーカコード"),
            where_eq(params, "pb_flag", "PBフラグ"),
            where_eq(params, "group_machine_code", "グループ機種コード"),
        ):
            if clause:
                where_clauses.append(clause)

        sql = build_sql(
            table_name="TD_MST_MCN",
            select_columns=select_cols,
            where_clauses=where_clauses,
            order_by='"機種コード" ASC',
            offset=offset,
            limit=limit,
        )
        items = ora_select_open_db(sql)

        payload: dict = {
            "ok": True,
            "table": "TD_MST_MCN",
            "count": len(items),
            "items": items,
        }

        if include_total:
            total_sql = build_count_sql("TD_MST_MCN", where_clauses)
            total_rows = ora_select_open_db(total_sql)
            payload["total"] = int(total_rows[0].get("TOTAL", 0)) if total_rows else 0

        return func.HttpResponse(
            json_body(payload),
            mimetype="application/json",
            status_code=200,
        )

    except ValueError as ve:
        return func.HttpResponse(
            json_body({"ok": False, "error": str(ve)}),
            mimetype="application/json",
            status_code=400,
        )
    except Exception as ex:
        return func.HttpResponse(
            json_body({"ok": False, "error": str(ex)}),
            mimetype="application/json",
            status_code=500,
        )
