# -*- coding: utf-8 -*-
"""第8步：Three.js 逐帧渲染导出 MP4 + 验证（渲染闸门）
node render.mjs：Puppeteer 无头 Chromium 逐帧 seek + JPEG 截帧 → ffmpeg h264+aac。
"""
import os, subprocess, sys, shutil
from common import cfg, step_banner, workdir

def find_ffmpeg():
    exe = shutil.which("ffmpeg")
    if exe:
        return exe
    from imageio_ffmpeg import get_ffmpeg_exe
    return get_ffmpeg_exe()

def main():
    work = workdir()
    step_banner(8, "导出",
        "Three.js 逐帧渲染导出MP4，并验证时长/编码/抽帧",
        "播放成片，满意就交付，不满意说哪段要改",
        "step8_导出 全部字段")
    out = os.path.join(work, "out", "final.mp4")
    os.makedirs(os.path.dirname(out), exist_ok=True)

    ffmpeg = find_ffmpeg()
    env = dict(os.environ, FFMPEG_BIN=ffmpeg)
    cmd = ["node", "render.mjs",
           "--quality=" + str(cfg("step8_导出.jpegQuality", 85))]
    print("导出命令：", " ".join(cmd), f"(FFMPEG_BIN={ffmpeg})")
    print(">>> 若导出失败，详见 references/EXPORT.md 的排查清单")
    subprocess.run(cmd, cwd=work, check=True, env=env)

    # 验证：时长 ≈ 音轨、双流齐全
    print(f"\n成片：{out}")
    if os.path.exists(out):
        print(f"大小：{os.path.getsize(out)/1024/1024:.1f} MB")
    r = subprocess.run([ffmpeg, "-i", out], capture_output=True, text=True)
    for line in r.stderr.splitlines():
        if "Duration" in line or "Stream #" in line:
            print("  " + line.strip())
    # 抽帧验证
    verify = os.path.join(work, "out", "verify.png")
    subprocess.run([ffmpeg, "-y", "-ss", "1", "-i", out, "-frames:v", "1", verify],
                   capture_output=True)
    print(">>> 播放验收 + 抽帧 out/verify.png，详见 references/EXPORT.md")

if __name__ == "__main__":
    main()