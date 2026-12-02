// my-3d-video · 场景注册表模板（替代 Remotion Scene.tsx）
// 03b-scene-gen.py 会按 storyboard.json 重新生成本文件；技术动画TD在此基础上精修。
// 约定：
//   build(THREE, ctx) → { group }   一次性搭建 3D 元素（Mesh 命名 = 分镜元素名，供焦点匹配）
//   update(ctx)                     每帧确定性更新；ctx = { t, local, step, lp, focus, sceneProgress, camera }
//   texts                           画面文字（DOM 覆盖层渲染，05a 会提取给用户审核）
// G-CLOCK 铁律：步骤切换只看 ctx.step（当前口播句）；ctx.lp 只做句内微动作。
// 禁止：Math.floor(ctx.lp * N) 做步骤切换、Date.now()、performance.now()。

export const FOCUS_MAP = {
  // 全局口播句 index → 焦点元素名（Mesh.name）
  // 0: "主体", 1: "点缀",
};

function mat(THREE, color, opts = {}) {
  return new THREE.MeshStandardMaterial({
    color, roughness: 0.45, metalness: 0.25,
    emissive: color, emissiveIntensity: 0.12, ...opts,
  });
}

const refs = {}; // build 时存入 Mesh 引用，update 时取用（确定性，无实时时钟）

export const SCENES = {
  main: {
    texts: [{ content: "示例标题", size: 72, color: "#FFFFFF", pos: "top" }],
    build(THREE) {
      const group = new THREE.Group();
      refs.hero = new THREE.Mesh(new THREE.TorusKnotGeometry(0.9, 0.28, 160, 24), mat(THREE, 0x2dd4ff));
      refs.hero.name = "主体"; refs.hero.position.set(0, 1, 0); group.add(refs.hero);
      refs.orb = new THREE.Mesh(new THREE.IcosahedronGeometry(0.5, 1), mat(THREE, 0xffb020));
      refs.orb.name = "点缀"; refs.orb.position.set(2.4, 0.6, -0.5); group.add(refs.orb);
      return { group };
    },
    update(ctx) {
      // 整体推进：场景级单调进度；微动作：句内 lp
      refs.hero.rotation.y = ctx.sceneProgress * Math.PI * 2;
      refs.hero.rotation.x = Math.sin(ctx.lp * Math.PI) * 0.15;
      refs.orb.position.y = 0.6 + Math.sin(ctx.sceneProgress * Math.PI * 4) * 0.25;
      // 运镜：camera 字段消费示例（轻微环绕）
      ctx.camera.position.x = Math.sin(ctx.sceneProgress * Math.PI * 0.5) * 1.2;
      ctx.camera.lookAt(0, 0.8, 0);
    },
  },
};