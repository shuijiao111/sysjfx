# -*- coding: utf-8 -*-
"""
run_all.py —— 一键复现入口
================================
依次执行：数据获取(01) → 数据清洗(02) → 商业模型(03) → 图表生成(04)。

用法：
    python run_all.py

交互式可视化大屏（需另起，会占用终端）：
    streamlit run scripts/05_dashboard.py
"""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SCRIPTS = ROOT / "scripts"

# 按分析流程顺序执行（05_dashboard 为交互式大屏，单独运行）
STEPS = ["01_load_save.py", "02_clean.py", "03_analysis.py", "04_visuals.py"]


def main() -> None:
    print("=" * 60)
    print("商业数据分析一键复现：国家统计局消费品市场分析")
    print("=" * 60)
    for name in STEPS:
        script = SCRIPTS / name
        print(f"\n{'=' * 60}\n>>> 运行 {name}\n{'=' * 60}")
        result = subprocess.run([sys.executable, str(script)], cwd=ROOT)
        if result.returncode != 0:
            print(f"\n[失败] {name} 退出码 {result.returncode}，流程中断。")
            sys.exit(result.returncode)

    print("\n" + "=" * 60)
    print("全部完成！")
    print("  图表  -> outputs/figures/  (fig01 ~ fig14)")
    print("  结果表 -> outputs/tables/  (m1 ~ m6)")
    print("启动交互大屏：streamlit run scripts/05_dashboard.py")
    print("=" * 60)


if __name__ == "__main__":
    main()
