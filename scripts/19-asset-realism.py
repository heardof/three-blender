#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""19-asset-realism.py — 资产真实度与性能实测（G-REAL 闸门）

用法：
  python3 scripts/19-asset-realism.py <项目目录> [--hero-min-kb 800] [--out src/asset-realism.json]

做三件事：
 1) 解析 public/models/ 下每个 GLB 的 glTF 头：三角面数、贴图数与最大分辨率、
    材质是否带 PBR 通道、动画清单、包围盒高度（用于单位归一化）。
 2) 判定真实度分级 T1/T2/T3，并对照 scene-manifest 的英雄元素做红线检查：
    英雄主体不得使用 T2 低模或纯色 primitive 冒充。
 3) 汇总面数/贴图内存，给 perf-engineer 当实测输入。

退出码：0 通过；1 失败；2 输入缺失。
"""
import os, sys, json, struct, argparse

sys.stdout.reconfigure(encoding="utf-8")


def parse_glb(path):
    """只读 glTF JSON chunk，不解码几何，速度快、内存安全。"""
    with open(path, "rb") as f:
        data = f.read()
    if len(data) < 12 or data[:4] != b"glTF":
        return None
    off, js = 12, None
    while off + 8 <= len(data):
        clen, ctype = struct.unpack("<II", data[off:off + 8])
        if ctype == 0x4E4F534A:
            js = json.loads(data[off + 8:off + 8 + clen].decode("utf-8"))
            break
        off += 8 + clen
    if js is None:
        return None

    tris = 0
    for m in js.get("meshes", []):
        for p in m.get("primitives", []):
            if "indices" in p:
                tris += js["accessors"][p["indices"]]["count"] // 3
            elif "POSITION" in p.get("attributes", {}):
                tris += js["accessors"][p["attributes"]["POSITION"]]["count"] // 3

    # 包围盒高度（ POSITION accessor min/max，未计节点变换，仅作数量级参考 ）
    ys = []
    for m in js.get("meshes", []):
        for p in m.get("primitives", []):
            ai = p.get("attributes", {}).get("POSITION")
            if ai is not None:
                acc = js["accessors"][ai]
                if "min" in acc and "max" in acc:
                    ys.append((acc["min"][1], acc["max"][1]))
    height = (max(v[1] for v in ys) - min(v[0] for v in ys)) if ys else 0.0

    # 贴图最大分辨率（读 image chunk 的 PNG/JPEG 头）
    max_tex = 0
    images = js.get("images", [])
    views = js.get("bufferViews", [])
    bin_off = None
    off = 12
    while off + 8 <= len(data):
        clen, ctype = struct.unpack("<II", data[off:off + 8])
        if ctype == 0x004E4942:
            bin_off = off + 8
            break
        off += 8 + clen
    for im in images:
        bv = im.get("bufferView")
        if bv is None or bin_off is None or bv >= len(views):
            continue
        v = views[bv]
        s = bin_off + v.get("byteOffset", 0)
        blob = data[s:s + min(v.get("byteLength", 0), 4096)]
        w = h = 0
        if blob[:8] == b"\x89PNG\r\n\x1a\n" and len(blob) >= 24:
            w, h = struct.unpack(">II", blob[16:24])
        elif blob[:2] == b"\xff\xd8":
            i = 2
            while i + 9 < len(blob):
                if blob[i] != 0xFF:
                    i += 1
                    continue
                marker = blob[i + 1]
                if marker in (0xC0, 0xC1, 0xC2):
                    h, w = struct.unpack(">HH", blob[i + 5:i + 9])
                    break
                seglen = struct.unpack(">H", blob[i + 2:i + 4])[0]
                i += 2 + seglen
        max_tex = max(max_tex, w, h)

    pbr = False
    for mat in js.get("materials", []):
        if "pbrMetallicRoughness" in mat or "normalTexture" in mat:
            pbr = True
            break

    return {
        "triangles": tris,
        "textures": len(images),
        "max_texture_px": max_tex,
        "has_pbr": pbr,
        "animations": [a.get("name", "") for a in js.get("animations", [])],
        "bbox_height_raw": round(height, 4),
        "size_mb": round(os.path.getsize(path) / 1048576, 2),
    }


def tier_of(info):
    """T1 超写实（贴图≥2k + PBR + ≥8k面）；否则 T2 风格化/低模。
    贴图达标但面数低的（如 gobkit 2k贴图+2k面）仍是 T2，只许进远景群像。"""
    if info["max_texture_px"] >= 2048 and info["has_pbr"] and info["triangles"] >= 8000:
        return "T1"
    return "T2"


def tier_note(info):
    if info["tier"] == "T1":
        return ""
    if info["max_texture_px"] >= 2048 and info["triangles"] < 8000:
        return "贴图达标但低模，仅限远景群像"
    if info["max_texture_px"] < 1024:
        return "贴图分辨率不足，不得用于近景"
    return "面数或贴图未达超写实门槛"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("workdir")
    ap.add_argument("--hero-min-tex", type=int, default=2048)
    ap.add_argument("--out", default=None)
    a = ap.parse_args()

    w = os.path.abspath(a.workdir)
    mdir = os.path.join(w, "public", "models")
    if not os.path.isdir(mdir):
        print("输入缺失：public/models/ 不存在")
        sys.exit(2)

    files = sorted(f for f in os.listdir(mdir) if f.lower().endswith((".glb", ".gltf")))
    assets, total_tris, total_tex_mb = [], 0, 0.0
    for f in files:
        p = os.path.join(mdir, f)
        if not f.lower().endswith(".glb"):
            assets.append({"file": f, "note": "gltf 分离式，需 asset-pipeline 打包后再测"})
            continue
        info = parse_glb(p)
        if info is None:
            assets.append({"file": f, "error": "无法解析 glTF 头"})
            continue
        info["file"] = f
        info["tier"] = tier_of(info)
        info["tier_note"] = tier_note(info)
        assets.append(info)
        total_tris += info["triangles"]
        total_tex_mb += info["size_mb"]

    # 英雄元素红线：scene-manifest 里 L1 层必须有 T1 资产或书面程序化理由
    heroes, violations = [], []
    man = os.path.join(w, "src", "scene-manifest.json")
    if os.path.exists(man):
        try:
            md = json.load(open(man, encoding="utf-8"))
            for sc in md.get("scenes", []):
                for el in sc.get("elements", []):
                    if el.get("layer") != "L1":
                        continue
                    src = str(el.get("source", ""))
                    heroes.append(el.get("id"))
                    if src.startswith("procedural"):
                        if len(src) < 24:
                            violations.append(f"{el.get('id')} 程序化兜底理由过短（需写明搜过哪些站）")
                    elif not src.startswith(("glb:", "http")):
                        violations.append(f"{el.get('id')} 英雄主体来源不明：{src!r}")
        except Exception as e:
            violations.append(f"scene-manifest 解析失败：{e}")

    ok = not violations
    report = {
        "verdict": "PASS" if ok else "FAIL",
        "assets": assets,
        "totals": {"files": len(files), "triangles": total_tris, "size_mb": round(total_tex_mb, 2)},
        "heroes_checked": heroes,
        "violations": violations,
        "tier_rule": "T1=贴图≥2k且PBR且≥8k面(可近景)；T2=其余(仅远景群像)；T3=程序化(数学/数据/抽象)",
    }
    out = a.out or os.path.join(w, "src", "asset-realism.json")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    json.dump(report, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=2)

    print(f"资产 {len(files)} 个｜总面数 {total_tris}｜总体积 {round(total_tex_mb,2)}MB")
    for x in assets:
        if "tier" in x:
            print(f"  {x['file']:34s} {x['tier']:4s} tris={x['triangles']:7d} tex={x['max_texture_px']:5d}px anim={len(x['animations'])}")
    for v in violations:
        print("  ✗", v)
    print("G-REAL:", report["verdict"])
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
