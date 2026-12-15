import argparse
import tempfile
import subprocess
from pathlib import Path


def probe_duration(video_path: str) -> float:
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=nw=1:nk=1", video_path],
        capture_output=True, text=True, check=True
    ).stdout.strip()
    return float(out)


def main():
    parser = argparse.ArgumentParser(description="将 9:16 竖屏母版与实时章节面板合成为 B站 16:9 横屏精装版（1920x1080）")
    parser.add_argument("--vertical-video", required=True, help="9:16 竖屏母版 MP4 路径")
    parser.add_argument("--panels-dir", required=True, help="包含 bili_ch_1.png .. bili_ch_N.png 的目录")
    parser.add_argument("--switches", required=True, help="章节切换时间戳（逗号分隔，共 N-1 个，例如 20.4,34.4,55.3,94.8,130.1）")
    parser.add_argument("--output", required=True, help="输出 B站 16:9 MP4 路径")
    parser.add_argument("--qc-grid", help="可选：自动输出 2x2 抽帧验收网格图片路径")
    args = parser.parse_args()

    dur = probe_duration(args.vertical_video)
    switches = [float(x.strip()) for x in args.switches.split(",") if x.strip()]
    if switches != sorted(set(switches)) or any(not 0 < x < dur for x in switches):
        parser.error("切换点须严格递增且位于片内")
    if Path(args.output).exists() or (args.qc_grid and Path(args.qc_grid).exists()):
        parser.error("请指定新的输出文件")
    panels_dir = Path(args.panels_dir)
    n_panels = len(switches) + 1
    panel_files = [panels_dir / f"bili_ch_{i}.png" for i in range(1, n_panels + 1)]
    for pf in panel_files:
        if not pf.exists():
            raise FileNotFoundError(f"缺少章节面板图: {pf}")

    cmd = ["ffmpeg", "-n", "-v", "error", "-i", args.vertical_video]
    loop_dur = f"{dur + 1.0:.2f}"
    for pf in panel_files:
        cmd += ["-loop", "1", "-t", loop_dur, "-i", str(pf)]

    fparts = ["[0:v]scale=608:1080:flags=lanczos,setsar=1[left]"]
    prev = "1:v"
    for idx, ts in enumerate(switches, 2):
        nxt = f"b{idx}"
        fparts.append(f"[{prev}][{idx}:v]overlay=0:0:enable='gte(t,{ts:.3f})'[{nxt}]")
        prev = nxt
    fparts.append(f"[{prev}][left]overlay=0:0:shortest=1[vout]")

    out_path = Path(args.output)
    out_path.parent.mkdir(parents=True, exist_ok=True)

    cmd += [
        "-filter_complex", ";".join(fparts),
        "-map", "[vout]", "-map", "0:a?",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "19",
        "-pix_fmt", "yuv420p", "-r", "30",
        "-c:a", "copy", "-movflags", "+faststart",
        str(out_path)
    ]
    subprocess.run(cmd, check=True)
    print(f"BILI_VIDEO_READY: {out_path} ({out_path.stat().st_size / (1024 * 1024):.1f} MB, {dur:.2f}s)")

    if args.qc_grid:
        qc_path = Path(args.qc_grid)
        qc_path.parent.mkdir(parents=True, exist_ok=True)
        # Pick 4 evenly distributed chapter timestamps for visual verification
        bounds = [0.0] + switches + [dur]
        idxs = [0, min(2, n_panels - 1), min(3, n_panels - 1), n_panels - 1]
        workspace = tempfile.TemporaryDirectory()
        tmp_frames = []
        for k, ci in enumerate(idxs, 1):
            t_mid = (bounds[ci] + bounds[ci + 1]) / 2.0
            tf = Path(workspace.name) / f"_bili_qc_{k}.jpg"
            subprocess.run(
                ["ffmpeg", "-n", "-v", "error", "-ss", f"{t_mid:.2f}", "-i", str(out_path),
                 "-frames:v", "1", "-q:v", "2", str(tf)],
                check=True
            )
            tmp_frames.append(tf)
        subprocess.run([
            "ffmpeg", "-n", "-v", "error",
            "-i", str(tmp_frames[0]), "-i", str(tmp_frames[1]),
            "-i", str(tmp_frames[2]), "-i", str(tmp_frames[3]),
            "-filter_complex", "[0:v][1:v]hstack=inputs=2[t];[2:v][3:v]hstack=inputs=2[b];[t][b]vstack=inputs=2,scale=1600:-2",
            "-frames:v", "1", "-q:v", "2", str(qc_path)
        ], check=True)
        workspace.cleanup()
        print(f"BILI_QC_GRID_READY: {qc_path}")


if __name__ == "__main__":
    main()
