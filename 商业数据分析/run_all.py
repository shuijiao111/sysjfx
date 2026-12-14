# -*- coding: utf-8 -*-
"""批量运行“商业数据分析”中的所有实验脚本，并记录成功/失败与耗时。"""
from pathlib import Path
import os
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parent
EXCLUDE = {"run_all.py", "cda_common.py"}

def discover():
    files = []
    for p in ROOT.rglob("*.py"):
        if p.name in EXCLUDE or "__pycache__" in p.parts:
            continue
        files.append(p)
    return sorted(files, key=lambda p: str(p.relative_to(ROOT)))

def main():
    files = discover()
    env = os.environ.copy()
    env["PYTHONUTF8"] = "1"
    env["PYTHONIOENCODING"] = "utf-8"
    lines = ["CDA 商业数据分析实验批量运行报告", f"Python: {sys.executable}", f"脚本数量: {len(files)}", ""]
    fails = []
    for i, f in enumerate(files, 1):
        rel = f.relative_to(ROOT)
        print(f"\n[{i}/{len(files)}] 运行 {rel}")
        t0 = time.time()
        r = subprocess.run([sys.executable, str(f)], cwd=str(ROOT), env=env,
                           capture_output=True, text=True, encoding="utf-8", errors="replace")
        dt = time.time() - t0
        ok = r.returncode == 0
        tail = (r.stdout or "").strip().splitlines()[-4:]
        if not ok:
            err = (r.stderr or "").strip().splitlines()[-8:]
            fails.append((str(rel), r.returncode, "\n".join(err)))
            lines.append(f"[FAIL] {rel}  ({dt:.1f}s)\n" + "\n".join(err))
            print("  FAIL", r.returncode, "；", " | ".join(err[-2:]))
        else:
            lines.append(f"[OK]   {rel}  ({dt:.1f}s)  " + " | ".join(tail[-1:]))
            print(f"  OK ({dt:.1f}s)")
    lines.append("")
    lines.append(f"总计: {len(files)}，成功: {len(files)-len(fails)}，失败: {len(fails)}")
    report = ROOT / "run_all_report.txt"
    report.write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines[-3:]))
    print("报告:", report)
    if fails:
        print("失败脚本:")
        for name, code, err in fails:
            print(" -", name, code, err.splitlines()[-1] if err else "")
        return 1
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
