from __future__ import annotations


from dataclasses import dataclass
from typing import Any


CREATE_FILE_MODE = 1
COPY_FILE_MODE = 2
READ_ONLY_MODE = 3
KAKUTEI_FILE_MODE = 4


try:
    import openpyxl  # type: ignore
except ImportError:  # pragma: no cover
    openpyxl = None


def _ensure_openpyxl() -> None:
    if openpyxl is None:
        raise RuntimeError(
            "openpyxl is required for StdExcel functions. "
            "Add 'openpyxl' to connect-db/requirements.txt (and pyproject.toml if used)."
        )


@dataclass
class _ExcelState:
    workbook: Any | None = None
    sheet: Any | None = None
    data: list[list[Any]] | None = None
    app_row: int = 0
    app_col: int = 0


_state = _ExcelState()


def open_excel_file(
    excel_file_name: str, open_mode: int, *, ee_flg: bool = True
) -> bool:
    _ensure_openpyxl()
    try:
        if open_mode == CREATE_FILE_MODE:
            _state.workbook = openpyxl.Workbook()
            _state.sheet = _state.workbook.active
        elif open_mode in (COPY_FILE_MODE, READ_ONLY_MODE, KAKUTEI_FILE_MODE):
            _state.workbook = openpyxl.load_workbook(excel_file_name)
            _state.sheet = _state.workbook.active
        else:
            raise ValueError(f"Unknown open_mode: {open_mode}")
        return False
    except Exception:
        _state.workbook = None
        _state.sheet = None
        return True


def check_sheet_name(sheet_name: str) -> bool:
    _ensure_openpyxl()
    if _state.workbook is None:
        return False
    if sheet_name in _state.workbook.sheetnames:
        _state.sheet = _state.workbook[sheet_name]
        return True
    return False


def sheet_data_memory_input() -> bool:
    _ensure_openpyxl()
    try:
        if _state.sheet is None:
            raise RuntimeError("Workbook/sheet is not opened")

        sh = _state.sheet

        # Determine rows by scanning column 1 until blank.
        i = 1
        while True:
            v = sh.cell(row=i, column=1).value
            if v is None or str(v).strip() == "":
                _state.app_row = i
                break
            i += 1

        # Determine cols by scanning row 1 until blank.
        i = 1
        while True:
            v = sh.cell(row=1, column=i).value
            if v is None or str(v).strip() == "":
                _state.app_col = i - 1
                break
            i += 1

        rows: list[list[Any]] = []
        for r in range(1, _state.app_row + 1):
            row_vals: list[Any] = []
            for c in range(1, _state.app_col + 1):
                row_vals.append(sh.cell(row=r, column=c).value)
            rows.append(row_vals)

        _state.data = rows
        return False
    except Exception:
        _state.workbook = None
        _state.sheet = None
        _state.data = None
        _state.app_row = 0
        _state.app_col = 0
        return True


def sheet_data_memory_output() -> bool:
    try:
        _state.data = None
        _state.app_row = 0
        _state.app_col = 0
        return False
    except Exception:
        return True


def close_excel_file(excel_file_name: str, close_mode: int) -> bool:
    _ensure_openpyxl()
    try:
        if _state.workbook is None:
            return False

        if excel_file_name:
            if close_mode in (CREATE_FILE_MODE, COPY_FILE_MODE, KAKUTEI_FILE_MODE):
                if close_mode == KAKUTEI_FILE_MODE and _state.sheet is not None:
                    # Best-effort sheet protection (password hashing differs vs Excel Interop).
                    prot = getattr(_state.sheet, "protection", None)
                    if prot is not None:
                        try:
                            prot.sheet = True
                            if hasattr(prot, "set_password"):
                                prot.set_password("kureshin")
                        except Exception:
                            pass
                _state.workbook.save(excel_file_name)
            elif close_mode == READ_ONLY_MODE:
                # No save
                pass
            else:
                raise ValueError(f"Unknown close_mode: {close_mode}")

        # Release
        _state.workbook = None
        _state.sheet = None
        _state.data = None
        _state.app_row = 0
        _state.app_col = 0
        return False
    except Exception:
        return True


def read_excel_file_close(tmp_str: str) -> None:
    """VB: ReadExcelFileClose."""
    err = close_excel_file(tmp_str, READ_ONLY_MODE)
    if err:
        raise RuntimeError(f"Failed to close Excel file: {tmp_str}")


# Accessors to mimic VB globals if needed


def get_app_data() -> list[list[Any]] | None:
    return _state.data


def get_app_row() -> int:
    return _state.app_row


def get_app_col() -> int:
    return _state.app_col
