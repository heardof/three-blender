#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""20-scene-audit.py — 置景清单完整性与落地审计（G-SCENE 闸门）

用法：python3 scripts/20-scene-audit.py <项目目录> [--min-landing 0.9]

检查：
 1) scene-manifest.json 每场八层 L0-L7 齐全，无空层
 2) 每个元素 12 个必填字段齐全
 3) 零占位词（等/其他/若干/一些/...）
 4) 密度/遮挡/留白/比例参照已量化
 5) 元素在 scenes.mjs 中的落地率（按 name / id 命中）
退出码：0 通过；1 失败；2 输入缺失。
"""
import os, sys, json, re, argparse

sys.stdout.reconfigure(encoding="utf-8")

LAYERS = ["L0", "L1", "L2", "L3", "L4", "L5", "L6", "L7"]
FIELDS = ["id", "name", "layer", "source", "pos", "rot", "scale",
          "bbox", "material", "lod", "grounding", "in_out"]
PLACEHOLDER = ["等等", "若干", "一些", "其他元素", "其它元素", "...", "…", "若干盏", "若干个"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("workdir")
    ap.add_argument("--min-landing", type=float, default=0.9)
    a = ap.parse_args()
    w = os.path.abspath(a.workdir)

    man = os.path.join(w, "src", "scene-manifest.json")
    if not os.path.exists(man):
        print("输入缺失：src/scene-manifest.json 不存在（置景总监未交付）")
        sys.exit(2)
    md = json.load(open(man, encoding="utf-8"))

    scene_code = ""
    sp = os.path.join(w, "src", "scenes.mjs")
    if os.path.exists(sp):
        scene_code = open(sp, encoding="utf-8").read()

    problems, stats = [], []
    total_el = landed = 0

    for sc in md.get("scenes", []):
        sid = sc.get("scene", "?")
        els = sc.get("elements", [])
        layers = {e.get("layer") for e in els}
        missing_layers = [L for L in LAYERS if L not in layers]
        if missing_layers:
            problems.append(f"{sid} 缺层：{','.join(missing_layers)}")

        hit = 0
        for e in els:
            total_el += 1
            eid = e.get("id", "?")
            # 批量元素（generator）按一条计，但必须有 count 与 seed
            if "generator" in e:
                if not e.get("count") or "seed" not in e:
                    problems.append(f"{eid} 批量元素缺 count 或 seed")
            miss = [f for f in FIELDS if f not in e and not (f in ("pos", "rot", "scale") and "generator" in e)]
            if miss:
                problems.append(f"{eid} 缺字段：{','.join(miss)}")
            blob = json.dumps(e, ensure_ascii=False)
            for pw in PLACEHOLDER:
                if pw in blob:
                    problems.append(f"{eid} 含占位词『{pw}』")
                    break
            src = str(e.get("source", ""))
            if e.get("layer") in ("L1", "L2", "L4"):
                if not src.startswith(("glb:", "http", "procedural:")):
                    problems.append(f"{eid} 来源不合规：{src[:40]!r}")
                elif src.startswith("procedural:") and len(src) < 24:
                    problems.append(f"{eid} 程序化兜底理由过短")
            name = str(e.get("name", ""))
            key = re.sub(r"[（(].*?[)）]", "", name).strip()
            if key and (key in scene_code or eid in scene_code):
                hit += 1
                landed += 1

        d = sc.get("density", {})
        for k in ("props_per_m2", "foreground_occlusion", "negative_space"):
            if k not in d:
                problems.append(f"{sid} density 缺 {k}")
        if not sc.get("scale_reference"):
            problems.append(f"{sid} 缺比例参照物 scale_reference")
        ns = d.get("negative_space")
        if isinstance(ns, (int, float)) and ns < 0.2:
            problems.append(f"{sid} 留白率 {ns} < 0.2，画面会糊成一团")

        rate = hit / len(els) if els else 0
        stats.append({"scene": sid, "elements": len(els), "landed": hit, "landing_rate": round(rate, 3)})
        if els and rate < a.min_landing:
            problems.append(f"{sid} 元素落地率 {rate:.0%} < {a.min_landing:.0%}")

    ok = not problems
    rep = {"verdict": "PASS" if ok else "FAIL", "scenes": stats,
           "total_elements": total_el, "landed": landed,
           "problems": problems, "min_landing": a.min_landing}
    out = os.path.join(w, "src", "scene-audit.json")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    json.dump(rep, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=2)

    for s in stats:
        print(f"  {s['scene']}: {s['elements']} 元素，落地 {s['landed']}（{s['landing_rate']:.0%}）")
    for p in problems[:25]:
        print("  ✗", p)
    if len(problems) > 25:
        print(f"  …另有 {len(problems)-25} 条")
    print("G-SCENE:", rep["verdict"])
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
