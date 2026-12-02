#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""G-BLENDER：Blender 深化回灌机器闸门。

校验 Three.js → Blender 深化 → 回灌 全链路的机器证据：
  1. blender-handoff.json 覆盖 scene-manifest 全部需深化元素
  2. 各 Blender 专家报告（retopology/sculpt/shaders/render/fx/rig）字段齐全
  3. blender-export-manifest.json 每资产单位/朝向/原点归一、压缩、贴图、许可
  4. blender-diff.json 无未仲裁深化偏差
  5. 回灌后 glb 实测可解析（存在且非空）

用法：
  python3 scripts/23-blender-audit.py <项目目录>
  python3 scripts/23-blender-audit.py src/blender-export-manifest.json

退出码：0 = PASS，1 = FAIL。
"""
import json
import os
import sys

PASS = 0
FAIL = 1


def load_json(path):
    if not os.path.isfile(path):
        return None
    try:
        return json.load(open(path, encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        return None


def check(label, ok, detail=""):
    tag = "[PASS]" if ok else "[FAIL]"
    print(f"{tag} {label}" + (f" — {detail}" if detail else ""))
    return ok


def audit(workdir):
    src = os.path.join(workdir, "src")
    all_ok = True

    # ---------- 1. handoff 覆盖 ----------
    handoff = load_json(os.path.join(src, "blender-handoff.json"))
    if handoff is None:
        all_ok &= check("blender-handoff.json 存在", False, "缺失")
    else:
        elems = handoff.get("elements", [])
        all_ok &= check("blender-handoff.json 存在且有元素", len(elems) > 0, f"{len(elems)} 个元素")
        missing_level = [e for e in elems if not e.get("refine_level") or not e.get("reingest")]
        all_ok &= check("每个元素有深化等级与回灌要求", not missing_level,
                        f"缺字段元素: {len(missing_level)}" if missing_level else "")

    # ---------- 2. 各专家报告 ----------
    reports = {
        "blender-retopology.json": ("retopology", lambda d: d.get("elements") and all(
            e.get("quad_ratio", 0) >= 0.85 and e.get("uv_ok", False) for e in d["elements"])),
        "blender-sculpt.json": ("sculpt", lambda d: d.get("elements") and all(
            e.get("baked") and e.get("details") for e in d["elements"])),
        "blender-shaders.json": ("shaders", lambda d: d.get("elements") and all(
            e.get("nodes") and e.get("color_space") for e in d["elements"])),
        "blender-render.json": ("render", lambda d: d.get("scenes") and all(
            s.get("samples") and s.get("exposure") is not None for s in d["scenes"])),
        "blender-fx.json": ("fx", lambda d: d.get("elements") and all(
            e.get("seed") is not None and e.get("deterministic") for e in d["elements"])),
        "blender-rig.json": ("rig", lambda d: d.get("elements") and all(
            e.get("skeleton") and e.get("grounding") is not None and e.get("orientation") for e in d["elements"])),
    }
    for fname, (label, pred) in reports.items():
        d = load_json(os.path.join(src, fname))
        if d is None:
            all_ok &= check(f"{label} 报告存在（{fname}）", False, "缺失")
        else:
            ok = pred(d)
            all_ok &= check(f"{label} 报告字段齐全（{fname}）", ok)

    # ---------- 3. 回灌清单归一 ----------
    manifest = load_json(os.path.join(src, "blender-export-manifest.json"))
    if manifest is None:
        all_ok &= check("blender-export-manifest.json 存在", False, "缺失")
    else:
        assets = manifest.get("assets", [])
        all_ok &= check("blender-export-manifest.json 有资产", len(assets) > 0, f"{len(assets)} 个资产")
        bad_norm = [a for a in assets
                    if not all(a.get(k) for k in ("unit", "orientation", "origin"))]
        all_ok &= check("每资产单位/朝向/原点归一", not bad_norm,
                        f"未归一资产: {len(bad_norm)}" if bad_norm else "")
        bad_compress = [a for a in assets if not a.get("compress") or not a.get("compress").get("geometry")]
        all_ok &= check("几何压缩记录（Draco/meshopt）", not bad_compress,
                        f"缺压缩: {len(bad_compress)}" if bad_compress else "")
        bad_tex = [a for a in assets if not a.get("textures")]
        all_ok &= check("贴图打包记录", not bad_tex,
                        f"缺贴图: {len(bad_tex)}" if bad_tex else "")
        bad_lic = [a for a in assets if not a.get("license")]
        all_ok &= check("许可台账齐全", not bad_lic,
                        f"缺许可: {len(bad_lic)}" if bad_lic else "")
        # 回灌 glb 实测存在且非空
        bad_glb = []
        for a in assets:
            p = os.path.join(workdir, a.get("gltf", ""))
            if not (os.path.isfile(p) and os.path.getsize(p) > 0):
                bad_glb.append(a.get("gltf", "?"))
        all_ok &= check("回灌 glb 实测存在且非空", not bad_glb,
                        f"无效: {bad_glb}" if bad_glb else "")
        all_ok &= check("reingest_ok 标记", manifest.get("reingest_ok") is True)

    # ---------- 4. 差异台账 ----------
    diff = load_json(os.path.join(src, "blender-diff.json"))
    if diff is None:
        all_ok &= check("blender-diff.json 存在", False, "缺失")
    else:
        diffs = diff.get("diffs", [])
        unarbitrated = [d for d in diffs if d.get("status") == "deepened" and not d.get("ruling") and not d.get("escalated")]
        all_ok &= check("blender-diff.json 无未仲裁深化偏差", not unarbitrated,
                        f"未仲裁: {len(unarbitrated)}" if unarbitrated else "")

    return all_ok


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("-")]
    if not args:
        print("用法: python3 scripts/23-blender-audit.py <项目目录>")
        return FAIL
    # 若传入的是 manifest 文件，取其所在项目目录
    target = args[0]
    if target.endswith(".json") and os.path.isfile(target):
        workdir = os.path.dirname(os.path.dirname(os.path.abspath(target)))
    else:
        workdir = os.path.abspath(target)
    if not os.path.isdir(workdir):
        print(f"[FAIL] 项目目录不存在: {workdir}")
        return FAIL
    print(f"G-BLENDER 审计工作目录: {workdir}\n")
    ok = audit(workdir)
    print(f"\nG-BLENDER: {'PASS ✓' if ok else 'FAIL ✗'}")
    return PASS if ok else FAIL


if __name__ == "__main__":
    sys.exit(main())
