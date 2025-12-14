from __future__ import annotations

import os
from datetime import datetime
from pathlib import Path
from typing import Iterable

from helpers.common import ora_literal
from modules.database.oracle_db import ora_ins_up_del_db


def get_file_name(file_name_buf: str) -> str:
    return os.path.basename(file_name_buf)


def get_folder_name(file_name_buf: str) -> str:
    return os.path.dirname(file_name_buf)


def get_all_files(
    folder: str,
    search_pattern: str,
    subfolder_chk: bool,
) -> list[str]:
    base = Path(folder)
    if subfolder_chk:
        return [str(p) for p in base.rglob(search_pattern) if p.is_file()]
    return [str(p) for p in base.glob(search_pattern) if p.is_file()]


def info_write_msg(
    user_nm_str: str, msg_str: str, *, now: datetime | None = None
) -> int:
    now = now or datetime.now()
    dt = now.strftime("%Y-%m-%d %H:%M:%S")

    sql = (
        " INSERT INTO TD_INFOMATION (発言日時, 発言者, メッセージ) "
        f" VALUES (TO_DATE({ora_literal(dt)}, 'YYYY-MM-DD HH24:MI:SS'), "
        f" {ora_literal(user_nm_str)}, {ora_literal(msg_str)})"
    )
    return ora_ins_up_del_db(sql)
