# -*- coding: utf-8 -*-
"""CDA 教材 Python 实验公共工具。

默认从桌面《1《CDA 一级认证教材：商业数据分析》》读取原始教材文件；
可通过环境变量 CDA_SOURCE 指定新的教材根目录。

本模块只依赖 pandas / numpy / matplotlib / openpyxl。
"""
from __future__ import annotations

import io
import json
import os
import sys
from contextlib import redirect_stdout
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

# ---------------------------------------------------------------------------
# 路径约定
# ---------------------------------------------------------------------------
DEFAULT_SOURCE = Path(r"C:\Users\牧濑红莉栖\Desktop\1《CDA 一级认证教材：商业数据分析》")
SOURCE_ROOT = Path(os.environ.get("CDA_SOURCE", str(DEFAULT_SOURCE)))
PROJECT_ROOT = Path(__file__).resolve().parent
OUTPUT_ROOT = PROJECT_ROOT / "outputs"
OUTPUT_ROOT.mkdir(parents=True, exist_ok=True)

# 中文字体
plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei", "Noto Sans CJK SC", "Arial Unicode MS"]
plt.rcParams["axes.unicode_minus"] = False
plt.rcParams["figure.dpi"] = 120
plt.rcParams["savefig.dpi"] = 160
plt.rcParams["savefig.bbox"] = "tight"


def src(*parts: str) -> Path:
    """拼接教材源文件路径并检查存在。"""
    p = SOURCE_ROOT.joinpath(*parts)
    if not p.exists():
        raise FileNotFoundError(f"找不到教材文件：{p}\n可设置环境变量 CDA_SOURCE 指向教材根目录")
    return p


def out_dir(name: str) -> Path:
    d = OUTPUT_ROOT / name
    d.mkdir(parents=True, exist_ok=True)
    return d


def read_csv_auto(path: Path, **kwargs) -> pd.DataFrame:
    """自适应编码读取 CSV（教材同时存在 UTF-8-SIG、GBK、GB18030 文件）。"""
    last = None
    for enc in ("utf-8-sig", "gbk", "gb18030", "latin1"):
        try:
            return pd.read_csv(path, encoding=enc, **kwargs)
        except UnicodeDecodeError as e:
            last = e
    raise last


def read_excel_sheet(path: Path, sheet_name, header=0, **kwargs) -> pd.DataFrame:
    return pd.read_excel(path, sheet_name=sheet_name, header=header, **kwargs)


class Report:
    """把推导过程、口径说明与关键结果同时打印到终端并写入文本。"""

    def __init__(self, title: str, output_dir: Path, filename: str = "实验报告.txt"):
        self.title = title
        self.output_dir = output_dir
        self.path = output_dir / filename
        self.lines: list[str] = []
        self.log(f"\n{'=' * 72}\n{title}\n{'=' * 72}")

    def log(self, *args):
        text = " ".join(str(a) for a in args)
        print(text)
        self.lines.append(text)

    def table(self, df: pd.DataFrame, n: int | None = None):
        with pd.option_context("display.max_rows", 100, "display.max_columns", 30,
                               "display.width", 200, "display.float_format", lambda x: f"{x:,.4f}".rstrip("0").rstrip(".")):
            text = df.head(n).to_string() if n else df.to_string()
        self.log(text)

    def save(self):
        self.path.write_text("\n".join(self.lines) + "\n", encoding="utf-8")
        return self.path


def save_fig(fig, output_dir: Path, name: str):
    path = output_dir / name
    fig.savefig(path)
    plt.close(fig)
    return path


def save_table(df: pd.DataFrame, output_dir: Path, name: str, excel=False):
    path = output_dir / name
    df.to_csv(path, index=False, encoding="utf-8-sig")
    if excel:
        df.to_excel(path.with_suffix(".xlsx"), index=False)
    return path


def safe_ratio(numerator, denominator, default=0.0):
    return default if denominator in (0, 0.0, None) or pd.isna(denominator) else numerator / denominator
