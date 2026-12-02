#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""21-transition-audit.py — 转场设计覆盖率与实现审计（G-TRANSITION 闸门）

用法：python3 scripts/21-transition-audit.py <项目目录> [--min-types 3]

检查：
 1) plan.json 的每个场景边界都有 transition-plan 记录（覆盖率必须 100%）
 2) 每条转场必填字段齐全：type/motivation/duration/easing/handles/audio/implementation
 3) 全片转场类型 ≥3 种，禁止全片一种
 4) 时长与 handles 合规；闪白类峰值不得超 1.6×
 5) main.mjs / scenes.mjs 中能找到对应实现痕迹
退出码：0 通过；1 失败；2 输入缺失。
"""
import os, sys, json, argparse

sys.stdout.reconfigure(encoding="utf-8")

REQ = ["id", "from", "to", "at", "type", "motivation", "duration",
       "easing", "handles", "implementation", "audio"]
FLASH_TYPES = {"light-flash", "flash", "光效闪白"}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("workdir")
    ap.add_argument("--min-types", type=int, default=3)
    a = ap.parse_args()
    w = os.path.abspath(a.workdir)

    plan_p = os.path.join(w, "src", "plan.json")
    tr_p = os.path.join(w, "src", "transition-plan.json")
    if not os.path.exists(plan_p):
        print("输入缺失：src/plan.json")
        sys.exit(2)
    plan = json.load(open(plan_p, encoding="utf-8"))
    scenes = plan.get("scenes", [])
    boundaries = [(scenes[i]["id"], scenes[i + 1]["id"], scenes[i + 1].get("start", 0))
                  for i in range(len(scenes) - 1)]

    problems = []
    trs = []
    if not os.path.exists(tr_p):
        if boundaries:
            problems.append("transition-plan.json 缺失，但存在场景边界")
    else:
        trs = json.load(open(tr_p, encoding="utf-8")).get("transitions", [])

    code = ""
    for f in ("main.mjs", "scenes.mjs"):
        p = os.path.join(w, "src", f)
        if os.path.exists(p):
            code += open(p, encoding="utf-8").read()

    covered = set()
    types = set()
    for t in trs:
        tid = t.get("id", "?")
        types.add(t.get("type", ""))
        covered.add((t.get("from"), t.get("to")))
        miss = [k for k in REQ if k not in t]
        if miss:
            problems.append(f"{tid} 缺字段：{','.join(miss)}")
        if len(str(t.get("motivation", ""))) < 6:
            problems.append(f"{tid} 动机缺失或过短（写不出动机的转场应删除）")
        h = t.get("handles", {})
        if h.get("in", 0) < 6 or h.get("out", 0) < 6:
            problems.append(f"{tid} handles 前后需各 ≥6 帧")
        dur = t.get("duration", 0)
        if not (0 <= dur <= 1.5):
            problems.append(f"{tid} 时长 {dur}s 超出 0–1.5s 合理区间")
        if t.get("type") in FLASH_TYPES:
            peak = t.get("implementation", {}).get("peak_exposure_ratio", 1.0)
            if peak > 1.6:
                problems.append(f"{tid} 闪白峰值 {peak}× > 1.6×，会触发 G-MOTION 闪烁失败")
        impl = json.dumps(t.get("implementation", {}), ensure_ascii=False)
        if len(impl) < 12:
            problems.append(f"{tid} 实现参数过少，无法施工")
        if code and t.get("type") and t["type"].replace("-", "") not in code.replace("-", "").replace("_", ""):
            problems.append(f"{tid} 类型 {t['type']} 在代码中找不到实现痕迹")

    for f, to, at in boundaries:
        if (f, to) not in covered:
            problems.append(f"边界 {f}→{to}（{at}s）无转场设计，禁止裸切")

    # 单场景片：边界为 0，类型数要求放宽
    need_types = a.min_types if len(boundaries) >= 3 else max(1, len(boundaries))
    if len(boundaries) and len(types) < need_types:
        problems.append(f"转场类型仅 {len(types)} 种 < {need_types} 种")

    ok = not problems
    rep = {"verdict": "PASS" if ok else "FAIL",
           "boundaries": len(boundaries), "transitions": len(trs),
           "coverage": (len(covered & {(f, t) for f, t, _ in boundaries}) / len(boundaries)) if boundaries else 1.0,
           "types": sorted(types), "problems": problems}
    out = os.path.join(w, "src", "transition-audit.json")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    json.dump(rep, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=2)

    print(f"场景边界 {len(boundaries)} 个｜转场 {len(trs)} 条｜类型 {len(types)} 种｜覆盖率 {rep['coverage']:.0%}")
    for p in problems[:20]:
        print("  ✗", p)
    print("G-TRANSITION:", rep["verdict"])
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
