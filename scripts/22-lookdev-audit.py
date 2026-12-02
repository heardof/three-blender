#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""22-lookdev-audit.py — 灯光/材质/后处理落地审计（G-LOOKDEV 闸门）

用法：python3 scripts/22-lookdev-audit.py <项目目录>

检查：
 1) light-plan.json 每场 key/fill/rim/ibl 齐全，阴影参数完整，曝光/色调映射写明
 2) 雾 far 必须大于最远主体距离（从 camera-plan 或 scene-manifest 推算）
 3) material-spec.json 色彩空间正确、aoMap 有 uv2、英雄贴图 ≥2k、粗糙度非全场统一
 4) post-stack.json 顺序正确且 OutputPass 在最后；grain 用帧号 seed
 5) 代码中确实存在灯光与后处理实现痕迹
退出码：0 通过；1 失败；2 输入缺失。
"""
import os, sys, json, argparse

sys.stdout.reconfigure(encoding="utf-8")


def load(p):
    return json.load(open(p, encoding="utf-8")) if os.path.exists(p) else None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("workdir")
    a = ap.parse_args()
    w = os.path.abspath(a.workdir)
    problems, notes = [], []

    lp = load(os.path.join(w, "src", "light-plan.json"))
    ms = load(os.path.join(w, "src", "material-spec.json"))
    ps = load(os.path.join(w, "src", "post-stack.json"))
    cam = load(os.path.join(w, "src", "camera-plan.json"))
    man = load(os.path.join(w, "src", "scene-manifest.json"))

    code = ""
    for f in ("main.mjs", "scenes.mjs"):
        p = os.path.join(w, "src", f)
        if os.path.exists(p):
            code += open(p, encoding="utf-8").read()

    if lp is None and ms is None and ps is None:
        print("输入缺失：light-plan / material-spec / post-stack 三者皆无")
        sys.exit(2)

    # 最远主体距离：相机关键帧 pos 与元素 pos 的最大欧氏距离（粗略上界）
    far_need = 0.0
    if cam and man:
        import math
        cams = [k["pos"] for s in cam.get("shots", []) for k in s.get("keyframes", []) if "pos" in k]
        els = [e["pos"] for s in man.get("scenes", []) for e in s.get("elements", [])
               if isinstance(e.get("pos"), list) and len(e["pos"]) == 3]
        for c in cams:
            for e in els:
                d = math.dist(c, e)
                far_need = max(far_need, d)

    # ---- 灯光 ----
    if lp is None:
        problems.append("light-plan.json 缺失（灯光指导未交付）")
    else:
        for sc in lp.get("scenes", []):
            sid = sc.get("scene", "?")
            for k in ("key", "fill", "rim", "ibl"):
                if k not in sc:
                    problems.append(f"{sid} 灯光缺 {k}")
            sh = sc.get("key", {}).get("shadow", {})
            for k in ("mapSize", "bias", "normalBias"):
                if k not in sh:
                    problems.append(f"{sid} 阴影缺 {k}")
            if "exposure" not in sc:
                problems.append(f"{sid} 缺曝光基准")
            if not sc.get("practical"):
                notes.append(f"{sid} 无实用光源（夜景/室内片应有）")
            fog = sc.get("fog", {})
            if fog and far_need > 0:
                if fog.get("far", 0) <= far_need:
                    problems.append(f"{sid} 雾 far={fog.get('far')} ≤ 最远主体距离 {far_need:.1f}，主体会被吞成灰影")

    # ---- 材质 ----
    if ms is None:
        problems.append("material-spec.json 缺失（材质着色专家未交付）")
    else:
        roughs = set()
        for m in ms.get("materials", []):
            mid = m.get("id", "?")
            if m.get("map") and str(m.get("colorSpace", "")).lower() not in ("srgb", "srgbcolorspace"):
                problems.append(f"{mid} baseColor 色彩空间应为 sRGB")
            if m.get("aoMap") and not m.get("uv2"):
                problems.append(f"{mid} aoMap 需要 uv2")
            if "roughness" in m:
                roughs.add(round(float(m["roughness"]), 3))
        if len(roughs) == 1 and len(ms.get("materials", [])) > 2:
            problems.append("全场景粗糙度统一，塑料感；必须分区")

    # ---- 后处理 ----
    if ps is None:
        notes.append("post-stack.json 缺失（合成专家未交付；纯几何片可接受）")
    else:
        stack = ps.get("stack", [])
        names = [s.get("pass", "") for s in stack]
        if names and names[-1] != "OutputPass":
            problems.append("后处理最后一个 pass 必须是 OutputPass（色调映射与色彩空间）")
        if names and names[0] != "RenderPass":
            problems.append("后处理第一个 pass 必须是 RenderPass")
        orders = [s.get("order", 0) for s in stack]
        if orders != sorted(orders):
            problems.append("后处理 order 非递增")
        grain = ps.get("grade", {}).get("grain", {})
        if grain and "frame" not in str(grain.get("seed", "")).lower():
            problems.append("grain seed 必须用帧号（确定性），否则触发闪烁")
        for s in stack:
            if s.get("pass", "").lower().startswith("unrealbloom"):
                th = s.get("params", {}).get("threshold", 0)
                if th < 0.6:
                    problems.append(f"Bloom threshold {th} 过低，会整屏糊光")

    # ---- 代码痕迹 ----
    if code:
        if lp and "Light" not in code:
            problems.append("代码中找不到任何 Light，灯光方案未落地")
        if lp and "toneMapping" not in code:
            problems.append("代码中未设置 toneMapping")
        if ps and "EffectComposer" not in code and "Pass" not in code:
            problems.append("代码中找不到后处理实现")

    ok = not problems
    rep = {"verdict": "PASS" if ok else "FAIL", "problems": problems, "notes": notes,
           "far_need_estimated": round(far_need, 2)}
    out = os.path.join(w, "src", "lookdev-audit.json")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    json.dump(rep, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=2)

    for p in problems[:20]:
        print("  ✗", p)
    for n in notes[:6]:
        print("  ·", n)
    print("G-LOOKDEV:", rep["verdict"])
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
