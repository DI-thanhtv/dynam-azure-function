from __future__ import annotations

from datetime import date, datetime


def _monday_of_week(dt: date) -> date:
    return dt.fromordinal(dt.toordinal() - dt.weekday())


def get_kaitensyu(data_str: str) -> date:
    dt = datetime.strptime(str(int(data_str)).zfill(8), "%Y%m%d").date()
    return _monday_of_week(dt)


def get_kaiten_tsuki(data_str: str) -> date:
    dt = datetime.strptime(str(int(data_str)).zfill(8), "%Y%m%d").date()
    return date(dt.year, dt.month, 1)


def get_string_date(data_str: date) -> str:
    return data_str.strftime("%Y%m%d")


def get_donyu_kbn(num_str: str) -> str:
    mapping = {
        "10": "新台（本体）",
        "11": "新台（セルのみ）倉庫枠",
        "12": "新台（セルのみ）継続枠",
        "20": "社外中古",
        "30": "社内中古",
        "90": "撤去",
        "40": "店内移動元",
        "41": "店内移動先",
        "42": "政策変更元",
        "43": "政策変更先",
        "31": "社内販売",
        "80": "社外販売",
    }
    return mapping.get(str(num_str), "")


def rate_kbn903(ps_kbn: str, rate: float) -> str:
    if str(ps_kbn) == "1":
        if rate < 1.0:
            return "0.5"
        if rate < 2.0:
            return "1.0"
        if rate < 3.0:
            return "2.0"
        return "4.0"

    if rate < 10.0:
        return "5.0"
    if rate < 20.0:
        return "10.0"
    return "20.0"


def rate_kbn905(ps_kbn: str, rate: float) -> str:
    """VB: RateKbn905 (same thresholds as 903)."""
    return rate_kbn903(ps_kbn, rate)


def get_dynam_ki(tmp_str: str) -> str:
    """VB: GetDynam_Ki

    Maps a YYYYMM string to a running "ki" index.
    VB starts at i=43 for year 2009 and increments per month in fiscal year
    starting April.
    """

    i = 43
    nen = 2009

    target = str(tmp_str)
    while True:
        for j in range(1, 13):
            if j <= 9:
                # Apr..Dec
                month = j + 3
                n = nen
            else:
                # Jan..Mar of next year
                month = j - 9
                n = nen + 1

            nen_getsu = f"{n}{month:02d}"
            if target == nen_getsu:
                return str(i)

        nen += 1
        i += 1


# ---- Batch entry points (stubs) ----


def evening_batch() -> None:
    raise NotImplementedError(
        "VB EveningBatch is a set of Oracle->CSV jobs; port later as needed."
    )


def night_batch() -> None:
    # VB was empty
    return None


def morning_batch() -> None:
    raise NotImplementedError(
        "VB MorningBatch calls SectionData/TblBkups; port later as needed."
    )


def batch_psen_db_insert() -> None:
    raise NotImplementedError(
        "VB BatchPsenDbInsert downloads CSV and inserts into Oracle; port later as needed."
    )
