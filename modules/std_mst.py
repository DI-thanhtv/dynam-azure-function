from __future__ import annotations

from datetime import date, datetime

from modules.database.oracle_db import ora_ins_up_del_db, ora_select_open_db

# ============================================================
# In-memory buffers (ported from VB StoreBuf/MachineBuf/...)
# ============================================================

store_buf: list[dict] = []
machine_buf: list[dict] = []
pmcn_buf: list[dict] = []
pft_buf: list[dict] = []


def mst_update_chk(tbl_name: str, *, today: date | None = None) -> bool:

    today = today or datetime.now().date()

    sql = f'SELECT MAX( 更新日 ) AS "直近更新日" FROM {tbl_name}'
    rows = ora_select_open_db(sql)

    mst_up_dat = ""
    if rows:
        v = rows[0].get("直近更新日", "")
        mst_up_dat = str(v)[:10] if v else ""

    if today.strftime("%Y/%m/%d") != mst_up_dat:
        ora_ins_up_del_db(f"DELETE FROM {tbl_name}")
        return True

    return False


# ---- Stubs / placeholders (VB had heavy UI + OleDb dependencies) ----


def memory_mst_store() -> None:
    global store_buf
    store_buf = ora_select_open_db("SELECT * FROM TD_MST_STORE ORDER BY 店舗コード ASC")


def memory_mst_machine() -> None:
    global machine_buf
    machine_buf = ora_select_open_db("SELECT * FROM TD_MST_MCN ORDER BY 機種コード ASC")


def memory_mst_pmcn() -> None:
    global pmcn_buf
    pmcn_buf = ora_select_open_db(
        "SELECT * FROM TD_MST_P_MCN ORDER BY Pセンサー機種名 ASC"
    )


def memory_mst_pft() -> None:
    global pft_buf
    pft_buf = ora_select_open_db(
        "SELECT * FROM TD_MST_PREFECT ORDER BY 都道府県コード ASC"
    )


def get_mst_dat_store(key_cd: str, f_ptn: int, get_col_no: int) -> str:
    cols = [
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
    ]
    if get_col_no < 1 or get_col_no > len(cols):
        return ""

    for r in store_buf:
        if f_ptn == 2:
            search = str(r.get("店舗コード", ""))
        else:
            search = str(r.get("店舗コード統合管理", ""))
        if str(key_cd) == search:
            return str(r.get(cols[get_col_no - 1], "") or "")
    return ""


def get_mst_dat_mcn(key_cd: str, f_ptn: int, get_col_no: int) -> str:
    cols = [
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
    ]
    if get_col_no < 1 or get_col_no > len(cols):
        return ""

    for r in machine_buf:
        if f_ptn == 2:
            search = str(r.get("HC機種コード", ""))
        else:
            search = str(r.get("機種コード", ""))
        if str(key_cd) == search:
            return str(r.get(cols[get_col_no - 1], "") or "")
    return ""


def get_mst_dat_pmcn(key_cd: str, get_col_no: int) -> str:
    cols = ["Pセンサー機種名", "機種コード"]
    if get_col_no < 1 or get_col_no > len(cols):
        return ""

    for r in pmcn_buf:
        if str(key_cd) == str(r.get("Pセンサー機種名", "")):
            return str(r.get(cols[get_col_no - 1], "") or "")
    return ""


def get_mst_dat_pft(key_cd: str, get_col_no: int) -> str:
    # special cases
    if key_cd == "東京":
        return "13" if get_col_no == 1 else ("東京" if get_col_no == 2 else "")
    if key_cd == "京都":
        return "26" if get_col_no == 1 else ("京都" if get_col_no == 2 else "")

    cols = ["都道府県コード", "都道府県名"]
    if get_col_no < 1 or get_col_no > len(cols):
        return ""

    for r in pft_buf:
        name = str(r.get("都道府県名", "") or "")
        if str(key_cd) in name:
            return str(r.get(cols[get_col_no - 1], "") or "")
    return ""
