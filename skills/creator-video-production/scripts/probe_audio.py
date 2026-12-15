import argparse
import re
import subprocess


def main():
    parser = argparse.ArgumentParser(description="测算音频总时长并按停顿拆分精确语音段时间戳")
    parser.add_argument("audio", help="音频文件路径（.m4a/.mp3/.wav）")
    parser.add_argument("--noise", default="-32dB", help="静音阈值（默认 -32dB，室内轻微空调/室外底噪可调 -28dB）")
    parser.add_argument("--min-silence", type=float, default=0.35, help="判定停顿的最短秒数（默认 0.35）")
    parser.add_argument("--denoise", action="store_true", help="先做 highpass=f=85,afftdn=nf=-25 降噪再测静音，防轻微环境底噪导致长段切不开")
    args = parser.parse_args()

    p_dur = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=nw=1:nk=1", args.audio],
        capture_output=True, text=True, check=True
    )
    dur = float(p_dur.stdout.strip())
    print(f"TOTAL DURATION: {dur:.2f}s ({int(dur // 60)}m{dur % 60:05.2f}s)\n")

    af = f"silencedetect=noise={args.noise}:d={args.min_silence}"
    if args.denoise:
        af = f"highpass=f=85,afftdn=nf=-25,{af}"

    stderr = subprocess.run(
        ["ffmpeg", "-i", args.audio, "-af", af, "-f", "null", "-"],
        capture_output=True, text=True, check=True
    ).stderr

    silences = []
    s_start = None
    for line in stderr.splitlines():
        m1 = re.search(r"silence_start:\s*([0-9.]+)", line)
        m2 = re.search(r"silence_end:\s*([0-9.]+)", line)
        if m1:
            s_start = float(m1.group(1))
        if m2 and s_start is not None:
            silences.append((s_start, float(m2.group(1))))
            s_start = None

    speech = []
    cur = 0.0
    for a, b in silences:
        if a - cur > 0.15:
            speech.append((cur, a))
        cur = b
    if dur - cur > 0.15:
        speech.append((cur, dur))

    print(f"Found {len(speech)} speech chunks:")
    for i, (a, b) in enumerate(speech, 1):
        print(f"{i:02d}. {a:6.2f}s -> {b:6.2f}s (dur={b - a:4.2f}s)")


if __name__ == "__main__":
    main()
