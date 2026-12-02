# -*- coding: utf-8 -*-
"""G-CLOCK 时钟一致性闸门（Three.js 版）：
1. 过程演示步骤必须由当前口播句 ctx.step 驱动；禁止 Math.floor(ctx.lp * N) 做步骤切换
   （否则每句口播都重播全部步骤，画面来回跳动）。
2. 禁止实时时钟：Date.now() / performance.now() / requestAnimationFrame 驱动动画
   （逐帧渲染必须确定性、可 seek）。
输入 src/scenes.mjs；输出 src/clock-report.json；FAIL 则 exit 1。
"""
import os, re, sys, json
sys.stdout.reconfigure(encoding="utf-8")
from common import workdir

def main():
    w = workdir()
    path = os.path.join(w, "src", "scenes.mjs")
    scene = open(path, encoding="utf-8").read()
    issues = []

    # 1. 句内进度驱动步骤切换：floor(lp*N) / floor(ctx.lp*N) / (lp*N|0)
    for m in re.finditer(r'(?:Math\.)?floor\(\s*(?:ctx\.)?lp\s*\*\s*\d+\s*\)|\(\s*(?:ctx\.)?lp\s*\*\s*\d+\s*\|\s*0\s*\)', scene):
        issues.append({
            "pattern": m.group(0),
            "problem": "用句内进度 lp 驱动步骤切换（floor(lp*N)），每句口播都会重播全部步骤，画面跳动且口播不对位",
            "fix": "步骤改由 ctx.step（当前口播句）决定；句内 lp 只驱动微动作；场景级进度用 ctx.sceneProgress（单调递增）",
        })

    # 2. 实时时钟（破坏确定性 seek）
    for pat, why in [
        (r'\bDate\.now\s*\(', "Date.now() 实时时钟"),
        (r'\bperformance\.now\s*\(', "performance.now() 实时时钟"),
        (r'\brequestAnimationFrame\s*\(', "requestAnimationFrame 实时循环"),
        (r'\bnew Date\s*\(\s*\)', "new Date() 实时时钟"),
    ]:
        if re.search(pat, scene):
            issues.append({
                "pattern": pat,
                "problem": f"{why}：逐帧渲染要求一切动画由 seek(frame) 确定性驱动，实时时钟会导致每次渲染结果不同、无法 seek",
                "fix": "改用 ctx.t / ctx.local / ctx.lp / ctx.sceneProgress 计算动画状态",
            })

    report = {
        "check": "过程演示时钟一致性 + 确定性 seek（Three.js）",
        "issues": issues,
        "verdict": "REVISION_REQUIRED" if issues else "PASS",
    }
    json.dump(report, open(os.path.join(w, "src", "clock-report.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=2)
    print(json.dumps(report, ensure_ascii=False, indent=2))
    sys.exit(1 if issues else 0)

if __name__ == "__main__":
    main()