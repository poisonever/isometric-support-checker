"""Local-first Streamlit app for reviewing isometric support schedules."""

from __future__ import annotations

import hashlib
from collections import Counter

import cv2
import fitz
import numpy as np
import pandas as pd
import streamlit as st

from support_labels import find_support_labels, make_excel

APP_TITLE = "等轴图支吊架清单助手 | Isometric Support Checker"
COLUMNS = ["图号", "页码", "支架编号", "管线归属", "来源", "核对完成", "备注"]


def candidate_row(page_number: int, support_id: str, source: str) -> dict[str, object]:
    return {
        "图号": "BZS",
        "页码": page_number,
        "支架编号": support_id,
        "管线归属": "",
        "来源": source,
        "核对完成": False,
        "备注": "",
    }


def extract_text_candidates(pdf_bytes: bytes) -> list[dict[str, object]]:
    candidates: list[dict[str, object]] = []
    with fitz.open(stream=pdf_bytes, filetype="pdf") as document:
        for page_index, page in enumerate(document):
            for label in find_support_labels(page.get_text("text")):
                candidates.append(candidate_row(page_index + 1, label, "PDF文本"))
    return candidates


def render_page(pdf_bytes: bytes, page_number: int, dpi: int = 120) -> np.ndarray:
    with fitz.open(stream=pdf_bytes, filetype="pdf") as document:
        page = document.load_page(page_number - 1)
        pixmap = page.get_pixmap(matrix=fitz.Matrix(dpi / 72, dpi / 72), alpha=False)
        image = np.frombuffer(pixmap.samples, dtype=np.uint8)
        return image.reshape(pixmap.height, pixmap.width, pixmap.n)[:, :, :3]


def extract_ocr_candidates(pdf_bytes: bytes) -> list[dict[str, object]]:
    try:
        import pytesseract
    except ImportError as exc:
        raise RuntimeError(
            "OCR 需要安装 Python 包 pytesseract 和 Windows Tesseract OCR 引擎。"
        ) from exc

    candidates: list[dict[str, object]] = []
    with fitz.open(stream=pdf_bytes, filetype="pdf") as document:
        for page_index, page in enumerate(document):
            pixmap = page.get_pixmap(matrix=fitz.Matrix(180 / 72, 180 / 72), alpha=False)
            rgb = np.frombuffer(pixmap.samples, dtype=np.uint8).reshape(
                pixmap.height, pixmap.width, pixmap.n
            )[:, :, :3]
            gray = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY)
            processed = cv2.threshold(
                gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU
            )[1]
            text = pytesseract.image_to_string(processed, config="--psm 11")
            for label in find_support_labels(text):
                row = candidate_row(page_index + 1, label, "OCR候选（未核对）")
                row["备注"] = "OCR置信度未评估；请对照图面确认"
                candidates.append(row)
    return candidates


st.set_page_config(page_title=APP_TITLE, layout="wide")
st.title(APP_TITLE)
st.warning(
    "本工具仅提取支架编号候选，不会自动判断支架属于哪条管线。"
    "多管线页面必须沿图面管道走向人工确认；短粗黑杠可作为查找支架位置的视觉线索，"
    "但不是自动关系判定结果。未确认记录将标记为‘待人工核对’。"
)
st.caption(
    "PDF 仅通过本机界面发送到绑定 127.0.0.1 的 Streamlit 进程处理；"
    "不调用云端 API，也不向第三方传输文件。Excel 在内存中生成。"
)

uploaded = st.file_uploader("选择本地等轴图 PDF", type=["pdf"])
if not uploaded:
    st.info("选择 PDF 后查看页面并核对清单。图号前缀默认为 BZS。")
    st.stop()

pdf_bytes = uploaded.getvalue()
file_key = hashlib.sha256(pdf_bytes).hexdigest()
if st.session_state.get("file_key") != file_key:
    st.session_state.file_key = file_key
    try:
        with fitz.open(stream=pdf_bytes, filetype="pdf") as document:
            st.session_state.page_count = len(document)
        st.session_state.records = extract_text_candidates(pdf_bytes)
    except Exception as exc:
        st.error("无法读取此 PDF。请确认文件有效且未加密。")
        st.exception(exc)
        st.stop()

page_count = st.session_state.page_count
if page_count < 1:
    st.error("PDF 中没有可显示的页面。")
    st.stop()

preview_column, action_column = st.columns([1.5, 1])
with preview_column:
    selected_page = st.number_input(
        "预览页码", min_value=1, max_value=page_count, value=1, step=1
    )
    try:
        st.image(
            render_page(pdf_bytes, int(selected_page)),
            caption=f"第 {selected_page} 页：沿管道走向核对支架归属",
            width="stretch",
        )
    except Exception as exc:
        st.error("页面渲染失败。")
        st.exception(exc)

with action_column:
    st.subheader("候选项")
    records = st.session_state.records
    text_count = sum(1 for row in records if row.get("来源") == "PDF文本")
    st.write(f"PDF 文本候选：{text_count} 项")
    if st.button("运行本地 OCR 扫描全部页面"):
        try:
            ocr_rows = extract_ocr_candidates(pdf_bytes)
            existing_counts = Counter((row["页码"], row["支架编号"]) for row in records)
            ocr_counts = Counter()
            added = []
            for row in ocr_rows:
                key = (row["页码"], row["支架编号"])
                ocr_counts[key] += 1
                if ocr_counts[key] > existing_counts[key]:
                    added.append(row)
            st.session_state.records = records + added
            st.success(f"新增 {len(added)} 个 OCR 编号候选；请人工核对。")
        except RuntimeError as exc:
            st.error(str(exc))
        except Exception as exc:
            st.error("本地 OCR 执行失败，请检查 pytesseract、Tesseract 和依赖安装。")
            st.exception(exc)
    with st.expander("可选 OCR 安装方法"):
        st.markdown(
            "1. 在虚拟环境执行 `python -m pip install -r requirements-ocr.txt`。\n"
            "2. 单独安装 Windows Tesseract OCR 引擎，并确保 `tesseract.exe` 在 PATH 中。\n"
            "3. OCR 仍只提供编号候选；它不判定支架与管线关系，也不提供可信度保证。"
        )

st.markdown(
    "**编辑清单：**每个支架一行。请根据图面走向填写‘管线归属’，"
    "完成编号和归属复核后再勾选‘核对完成’。"
)
if not st.session_state.records:
    st.info("没有找到 PDF 文本候选；可手工新增行或尝试 OCR。")

editor_key = f"support_editor_{file_key}_{len(st.session_state.records)}"
edited = st.data_editor(
    pd.DataFrame(st.session_state.records, columns=COLUMNS),
    num_rows="dynamic",
    width="stretch",
    hide_index=True,
    key=editor_key,
    column_config={
        "图号": st.column_config.TextColumn("图号", help="默认 BZS，可编辑"),
        "页码": st.column_config.NumberColumn("页码", min_value=1, step=1, format="%d"),
        "支架编号": st.column_config.TextColumn(
            "支架编号", help="如 NC480.537、NB600.512C"
        ),
        "管线归属": st.column_config.TextColumn(
            "管线归属", help="必须按图面走向人工确认"
        ),
        "来源": st.column_config.TextColumn("来源", disabled=True),
        "核对完成": st.column_config.CheckboxColumn("核对完成"),
        "备注": st.column_config.TextColumn("备注"),
    },
)
st.session_state.records = edited.fillna("").to_dict(orient="records")
records = st.session_state.records
checked_count = sum(
    1 for row in records
    if bool(row.get("核对完成"))
    and str(row.get("支架编号", "")).strip()
    and str(row.get("管线归属", "")).strip()
)
st.caption(
    f"清单 {len(records)} 行 · 已核对 {checked_count} 行 · "
    f"待人工核对 {len(records) - checked_count} 行"
)
if records:
    st.download_button(
        "下载 Excel 清单",
        data=make_excel(records),
        file_name="BZS_支吊架清单.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    )
else:
    st.button("下载 Excel 清单", disabled=True)