"""Support annotation candidate matching and Excel export helpers."""
from __future__ import annotations
import io
import re
from typing import Any
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter
_LABEL_RE = re.compile(r"\bN[BC]\s*\d{3,4}\s*[.-]\s*\d{3,4}\s*[A-Z]?\b", re.IGNORECASE)
def normalize_support_label(value: str) -> str:
    """Normalize spacing and use a dot as the support-label separator."""
    return re.sub(r"\s+", "", value.upper()).replace("-", ".")
def find_support_labels(text: str) -> list[str]:
    """Return unique NC/NB-style support-label candidates found in text."""
    return [normalize_support_label(match.group(0)) for match in _LABEL_RE.finditer(text)]
def verification_status(row: dict[str, Any]) -> str:
    """Only mark a row checked when the user confirms both label and pipe line."""
    support_id = str(row.get("支架编号", "") or "").strip()
    pipeline = str(row.get("管线归属", "") or "").strip()
    return "已核对" if bool(row.get("核对完成", False)) and support_id and pipeline else "待人工核对"
def make_excel(rows: list[dict[str, Any]]) -> bytes:
    """Build an in-memory workbook with one output row per support record."""
    workbook = Workbook()
    sheet = workbook.active
    sheet.title = "支吊架清单"
    sheet.append(["序号", "图号", "页码", "支架编号", "管线归属", "候选来源", "人工核对状态", "备注"])
    for index, row in enumerate(rows, start=1):
        sheet.append([index, str(row.get("图号", "BZS") or "BZS").strip(), row.get("页码", ""),
            str(row.get("支架编号", "") or "").strip(), str(row.get("管线归属", "") or "").strip(),
            str(row.get("来源", "") or ""), verification_status(row), str(row.get("备注", "") or "")])
    header_fill = PatternFill("solid", fgColor="1F4E78")
    for cell in sheet[1]:
        cell.font = Font(color="FFFFFF", bold=True)
        cell.fill = header_fill
        cell.alignment = Alignment(horizontal="center", vertical="center")
    for row_index in range(2, sheet.max_row + 1):
        if sheet.cell(row_index, 7).value != "已核对":
            sheet.cell(row_index, 7).fill = PatternFill("solid", fgColor="FFF2CC")
        for cell in sheet[row_index]:
            cell.alignment = Alignment(vertical="top", wrap_text=True)
    for column, width in enumerate([8, 14, 10, 20, 24, 22, 18, 54], start=1):
        sheet.column_dimensions[get_column_letter(column)].width = width
    sheet.freeze_panes = "A2"
    sheet.auto_filter.ref = sheet.dimensions
    output = io.BytesIO()
    workbook.save(output)
    return output.getvalue()