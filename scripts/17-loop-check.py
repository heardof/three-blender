#!/usr/bin/env python3
"""17-loop-check.py — 无缝循环质检（simcraft code-loop/check_loop.py 的本技能封装）。

用法：python3 scripts/17-loop-check.py <视频.mp4> [--heat blink.png] [--no-fail]
检查三件事：接缝（seam）、冻结（freeze）、闪烁（blink）。
自动定位 vendored check_loop.py 并注入 FFMPEG（FFMPEG_BIN / imageio-ffmpeg 兜底）。
退出码：0 通过；1 有检查失败（--no-fail 时只报告不失败）。
"""
import os, sys, shutil, subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
CHECK = os.path.normpath(os.path.join(HERE, "..", "vendor", "simcraft", "skills", "video", "code-loop", "scripts", "check_loop.py"))

def ffmpeg():
    ff = os.environ.get("FFMPEG") or os.environ.get("FFMPEG_BIN") or shutil.which("ffmpeg")
    if not ff:
        try:
            import imageio_ffmpeg
            ff = imageio_ffmpeg.get_ffmpeg_exe()
        except Exception:
            ff = "ffmpeg"
    return ff

def main():
    if len(sys.argv) < 2:
        print(__doc__); sys.exit(2)
    if not os.path.exists(CHECK):
        print(f"BLOCKED: 未找到 vendored check_loop.py：{CHECK}"); sys.exit(2)
    env = dict(os.environ, FFMPEG=ffmpeg())
    r = subprocess.run([sys.executable, CHECK, *sys.argv[1:]], env=env)
    sys.exit(r.returncode)

if __name__ == "__main__":
    main()