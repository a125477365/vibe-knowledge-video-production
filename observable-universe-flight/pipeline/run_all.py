#!/usr/bin/env python3
"""《从地球飞向可观测宇宙边缘》一键流水线 v23。

阶段: generate -> record -> hud -> narrate -> encode
用法: python run_all.py [--stage generate|record|hud|narrate|encode|all]
                        [--scale 720|2160] [--dry-run]
配置改下面 CONFIG 区, 或用同名环境变量覆盖 (如 SE_SCRIPTS_DIR)。
录制阶段需要 Windows 桌面会话 + SpaceEngine 前台运行; 其余阶段跨平台。
"""
import argparse
import os
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))

# ============================ CONFIG ============================
CONFIG = dict(
    # SpaceEngine 脚本目录 (addons/<你的mod>/scripts), 录制前把 .se 放这里
    SE_SCRIPTS_DIR=r"C:\Program Files (x86)\Steam\steamapps\common\SpaceEngine\addons\museflight\scripts",
    # 录制驱动模式文件与计划任务名 (没有驱动时留空, 按 README 手动录制)
    DRIVER_MODE_FILE=r"D:\muse2\ell_v9_mode.txt",
    DRIVER_TASK="MuseEllV9",
    # 游戏内逐帧录制输出目录 (f%07d.jpg, 3840x2160, 24fps)
    FRAMES_DIR=r"D:\muse2\se_frames_full23",
    FFMPEG="ffmpeg",
    PYTHON=sys.executable,
    SCALE=720,               # HUD/编码高度: 720 预览 / 2160 母版
    START_FRAME=192,         # 8 秒预热帧, 编码/HUD 从此帧起 = t 0
    N_FRAMES=26928,          # 1122 秒 x 24fps
    NARRATION_AUDIO="narration_v18.mp3",   # 解说音频 (1122 秒, 待按 v23 稿重合成), 见 README 合成说明
    SUBTITLES="subtitles.srt",
    OUTPUT_NAME="full23_final.mp4",
)
for _k in CONFIG:
    if os.environ.get(_k):
        CONFIG[_k] = type(CONFIG[_k])(os.environ[_k])
# ================================================================


def run(cmd, dry=False, cwd=HERE):
    print("+", " ".join(str(c) for c in cmd), flush=True)
    if dry:
        return
    subprocess.run(cmd, check=True, cwd=cwd)


def stage_generate(dry=False):
    """生成飞行脚本 full_single23.se + timeline + audit (约 1 分钟)。"""
    run([CONFIG["PYTHON"], os.path.join(HERE, "build_full_single_v23.py")], dry)
    if not dry:
        os.makedirs(os.path.join(HERE, "output"), exist_ok=True)
        for src, dst in [
                (os.path.join(HERE, "se_v9x", "full_single23.se"), "full_single23.se"),
                (os.path.join(HERE, "timeline_full_single23.json"), "timeline_full_single23.json"),
                (os.path.join(HERE, "audit_full_single23.json"), "audit_full_single23.json")]:
            shutil.copy(src, os.path.join(HERE, "output", dst))
    print("generate done: output/full_single23.se")


def stage_record(dry=False):
    """把 .se 放进游戏脚本目录, 写驱动模式文件并触发录制。

    前置: SpaceEngine 已启动并在前台 (无边框 3840x2160), 预热完成。
    无驱动时: 在游戏内运行脚本 full_single23.se 并开启逐帧录制 (Ctrl+F9),
    录满 27200 帧后停止, 帧目录改名为 CONFIG['FRAMES_DIR']。
    """
    src = os.path.join(HERE, "output", "full_single23.se")
    dst_dir = CONFIG["SE_SCRIPTS_DIR"]
    print(f"copy {src} -> {dst_dir}")
    if not dry:
        os.makedirs(dst_dir, exist_ok=True)
        shutil.copy(src, os.path.join(dst_dir, "full_single23.se"))
    need = CONFIG["START_FRAME"] + CONFIG["N_FRAMES"] + 60
    mode = f"record:full_single23.se:{need}:1800:0"
    print("driver mode:", mode, "->", CONFIG["DRIVER_MODE_FILE"])
    if not dry and CONFIG["DRIVER_MODE_FILE"]:
        with open(CONFIG["DRIVER_MODE_FILE"], "w") as f:
            f.write(mode + "\n")
    if CONFIG["DRIVER_TASK"]:
        run(["schtasks", "/run", "/tn", CONFIG["DRIVER_TASK"]], dry)
    print("record triggered; wait for frames in", CONFIG["FRAMES_DIR"])


def stage_hud(dry=False):
    """逐帧叠 HUD/导航图 (数值与画面同秒, 来自同一 timeline)。"""
    out = os.path.join(HERE, "output", f"frames_hud{CONFIG['SCALE']}")
    run([CONFIG["PYTHON"], os.path.join(HERE, "overlay_hud.py"),
         CONFIG["FRAMES_DIR"], out,
         str(CONFIG["START_FRAME"]), str(CONFIG["N_FRAMES"]),
         str(CONFIG["SCALE"]),
         "--timeline", os.path.join(HERE, "output", "timeline_full_single23.json"),
         "--mw-img", os.path.join(HERE, "assets", "milkyway_reconstruction.jpg")], dry)
    print("hud done:", out)


def stage_encode(dry=False, narrate=True):
    """编码: HUD 帧 + 解说 + 字幕烧录 -> 成片。narrate=False 只出无解说版。"""
    frames = os.path.join(HERE, "output", f"frames_hud{CONFIG['SCALE']}",
                          "f%07d.jpg")
    out = os.path.join(HERE, "output", CONFIG["OUTPUT_NAME"])
    cmd = [CONFIG["FFMPEG"], "-y", "-framerate", "24",
           "-start_number", str(CONFIG["START_FRAME"]), "-i", frames,
           "-frames:v", str(CONFIG["N_FRAMES"])]
    if narrate:
        cmd += ["-i", os.path.join(HERE, CONFIG["NARRATION_AUDIO"])]
        style = ("FontName=Microsoft YaHei,FontSize=22,"
                 "PrimaryColour=&HFFFFFF,OutlineColour=&H80000000,"
                 "BorderStyle=1,Outline=2,Shadow=0,Alignment=2,MarginV=95")
        srt = CONFIG["SUBTITLES"].replace("\\", "/").replace(":", "\\:")
        cmd += ["-vf", f"subtitles={srt}:force_style='{style}'",
                "-c:a", "aac", "-b:a", "160k", "-shortest"]
    cmd += ["-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
            "-pix_fmt", "yuv420p", "-movflags", "+faststart", out]
    run(cmd, dry)
    print("encode done:", out)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--stage", default="all",
                    choices=["generate", "record", "hud", "narrate",
                             "encode", "all"])
    ap.add_argument("--scale", type=int, default=None, choices=[720, 2160])
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    if a.scale:
        CONFIG["SCALE"] = a.scale
    stages = (["generate", "record", "hud", "narrate"] if a.stage == "all"
              else [a.stage])
    for st in stages:
        print(f"=== stage {st} (scale={CONFIG['SCALE']}) ===")
        if st == "generate":
            stage_generate(a.dry_run)
        elif st == "record":
            stage_record(a.dry_run)
            if a.stage == "all":
                print("录制需在 Windows 上完成并确认帧数后, 再跑 "
                      "--stage hud 与 --stage narrate")
                break
        elif st == "hud":
            stage_hud(a.dry_run)
        elif st == "narrate":
            stage_encode(a.dry_run, narrate=True)
        elif st == "encode":
            stage_encode(a.dry_run, narrate=False)


if __name__ == "__main__":
    main()
