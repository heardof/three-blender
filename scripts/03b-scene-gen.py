# -*- coding: utf-8 -*-
"""从分镜详案 storyboard.json 生成 scenes.mjs（Three.js 3D 画面代码）
让 05a-screen-text.py 有东西可提取；画面文字先于口播字幕出现。

输入：src/storyboard.json（分镜专家团的详细元素清单）
输出：src/scenes.mjs（技术动画TD在此基础上精修材质/灯光/运镜/过程演示）
"""
import json, os
from common import workdir, step_banner

def js(s):
    return json.dumps(s, ensure_ascii=False)

GEO = {
    "sphere": "new THREE.SphereGeometry(0.55, 48, 32)",
    "box": "new THREE.BoxGeometry(0.9, 0.9, 0.9)",
    "cylinder": "new THREE.CylinderGeometry(0.45, 0.45, 1.1, 48)",
    "cone": "new THREE.ConeGeometry(0.55, 1.1, 48)",
    "torus": "new THREE.TorusGeometry(0.55, 0.2, 24, 96)",
    "knot": "new THREE.TorusKnotGeometry(0.6, 0.2, 160, 24)",
    "icosahedron": "new THREE.IcosahedronGeometry(0.6, 1)",
    "chart": "new THREE.BoxGeometry(0.5, 1.4, 0.5)",
    "model": "new THREE.IcosahedronGeometry(0.6, 1)",  # GLTF 模型由 TD 用 GLTFLoader 替换
    "shape": "new THREE.BoxGeometry(0.9, 0.9, 0.9)",
}
PALETTE = ["0x2dd4ff", "0xffb020", "0x7c5cff", "0x34d399", "0xff6b81", "0xf472b6"]

def gen_scenes(scenes):
    parts = ['''// 由 03b-scene-gen.py 从 storyboard.json 生成 —— Three.js 场景注册表
// G-CLOCK：步骤切换只看 ctx.step；ctx.lp 只做句内微动作；禁止实时时钟。
function mat(THREE, color, opts = {}) {
  return new THREE.MeshStandardMaterial({ color, roughness: 0.45, metalness: 0.25,
    emissive: color, emissiveIntensity: 0.12, ...opts });
}
export const FOCUS_MAP = {
''']
    # FOCUS_MAP：每场第 i 句 → 第 i 个主体（TD 可改）
    gi = 0
    for sc in scenes:
        subs = sc.get("subjects", []) or []
        n_lines = len(sc.get("lines", [])) if sc.get("lines") else max(1, len(subs))
        for i in range(n_lines):
            if subs:
                parts.append(f'  {gi}: {js(subs[i % len(subs)].get("name", "主体"))},\n')
            gi += 1
    parts.append("};\n\nexport const SCENES = {\n")

    for idx, sc in enumerate(scenes):
        sid = sc.get("id", f"scene{idx+1}")
        texts = sc.get("texts", []) or []
        subs = sc.get("subjects", []) or []
        decos = sc.get("decorations", []) or []
        viz = sc.get("dataViz", []) or []
        text_js = ",\n".join(
            f'      {{ content: {js(t.get("content", ""))}, size: {t.get("size", 60)}, color: {js(t.get("color", "#FFFFFF"))}, pos: {js(t.get("pos", "center"))} }}'
            for t in texts)

        mesh_lines = []
        names = []
        all_items = [(it, "subject") for it in subs] + [(it, "viz") for it in viz] + [(it, "deco") for it in decos]
        for i, (it, kind) in enumerate(all_items):
            name = it.get("name", f"元素{i+1}")
            names.append(name)
            geo = GEO.get(it.get("type", "shape"), GEO["shape"])
            color = PALETTE[i % len(PALETTE)]
            x = (i - (len(all_items) - 1) / 2) * 2.0
            scale = 0.5 if kind == "deco" else 1.0
            y = 0.6 if kind == "deco" else 1.0
            mesh_lines.append(
                f'      r[{js(name)}] = new THREE.Mesh({geo}, mat(THREE, {color}));\n'
                f'      r[{js(name)}].name = {js(name)};\n'
                f'      r[{js(name)}].position.set({x:.2f}, {y}, {(-0.4 if kind == "deco" else 0):.1f});\n'
                f'      r[{js(name)}].scale.setScalar({scale});\n'
                f'      group.add(r[{js(name)}]);')
        meshes = "\n".join(mesh_lines) or '      // TD：按分镜补充 3D 元素'
        names_js = ", ".join(js(n) for n in names)
        parts.append(f'''  {js(sid)}: {{
    texts: [
{text_js or '      { content: "", size: 60, color: "#FFFFFF", pos: "center" }'}
    ],
    build(THREE) {{
      const group = new THREE.Group();
      const r = this._r = {{}};
{meshes}
      return {{ group }};
    }},
    update(ctx) {{
      const r = this._r || {{}};
      const names = [{names_js}];
      names.forEach((n, i) => {{
        const m = r[n]; if (!m) return;
        // 步骤驱动揭示（确定性、可 seek）：第 i 个元素在第 i 句内 0→1 立起
        const reveal = ctx.step > i ? 1 : ctx.step === i ? Math.min(1, ctx.lp / 0.2) : 0.001;
        const base = m.userData.baseScale ?? (m.userData.baseScale = m.scale.x || 1);
        m.scale.setScalar(base * Math.max(0.001, reveal));
        // 微动作：句内 lp 只做轻旋转/浮动
        m.rotation.y = ctx.sceneProgress * Math.PI * 2 + i * 0.7;
      }});
      // 运镜：轻微环绕（camera 字段消费；TD 按 camera-plan.json 精修）
      ctx.camera.position.x = Math.sin(ctx.sceneProgress * Math.PI * 0.5) * 1.4;
      ctx.camera.lookAt(0, 0.8, 0);
    }},
  }},
''')
    parts.append("};\n")
    return "".join(parts)

def main():
    work = workdir()
    step_banner(3, "3D 画面代码生成",
        "从分镜详案生成 scenes.mjs（Three.js 场景静态稿），此时不生成口播字幕",
        "看生成的画面是否包含分镜要求的全部元素",
        "分镜元素清单")
    src = os.path.join(work, "src", "storyboard.json")
    out = os.path.join(work, "src", "scenes.mjs")
    if not os.path.exists(src):
        print(f"需要分镜详案：{src}")
        print('格式：{"scenes":[{"id":"s1","background":{"type":"gradient","color":"0x06142e"},"texts":[{"content":"...","size":60,"color":"#fff","pos":"center"}],"subjects":[{"name":"信封","type":"box"}]}]}')
        return
    data = json.load(open(src, encoding="utf-8"))
    scenes = data.get("scenes", data) if isinstance(data, dict) else data
    code = gen_scenes(scenes)
    open(out, "w", encoding="utf-8").write(code)
    print(f"生成 {len(scenes)} 个 3D 场景 → {out}")
    print(">>> 现在可以跑 05a-screen-text.py 提取画面文字给用户审核了")
    print(">>> 用户确认画面文字后，才进入配音和字幕")

if __name__ == "__main__":
    main()