"""Plan, illustrate and assemble a city film locally. All frame ranges are half-open."""

import argparse
import array
import base64
import json
import math
import subprocess
import sys
import tempfile
import urllib.request
from pathlib import Path

CITIES = [
    "shanghai",
    "beijing",
    "guangzhou",
    "hong-kong",
    "shenzhen",
    "nantong",
    "chongqing",
    "dalian",
    "xian",
    "zhengzhou",
]
FPS = 30
ROOT = Path(__file__).resolve().parents[1]


def check_brief(path):
    brief = json.loads(path.read_text(encoding="utf-8-sig"))
    for key in [
        "city",
        "english",
        "title",
        "tagline",
        "palette",
        "concept",
        "sound",
        "final",
    ]:
        if not isinstance(brief.get(key), str) or not brief[key].strip():
            raise SystemExit("缺少字段 " + key)
    subjects = brief.get("shots")
    if (
        not isinstance(subjects, list)
        or len(subjects) != 30
        or not all(isinstance(x, str) and x.strip() for x in subjects)
    ):
        raise SystemExit("shots 需要 30 个非空镜头名")
    return brief


def ffmpeg(*args):
    return [
        "ffmpeg",
        "-hide_banner",
        "-loglevel",
        "error",
        "-nostdin",
        "-y",
        *map(str, args),
    ]


def beats(music):
    # Hold the opening and finale. Accelerate toward the last cut.
    lengths = [36, 30, 27, 24, 24, 21, 21, 18, 18, 18] + [15] * 9 + [12] * 10
    cuts = [0]
    for length in lengths:
        cuts.append(cuts[-1] + length)
    cuts.append(600)
    if not music:
        return cuts
    raw = subprocess.check_output(
        ffmpeg("-i", music, "-t", 20, "-vn", "-ac", 1, "-ar", 12000, "-f", "s16le", "-")
    )
    samples = array.array("h", raw)
    if sys.byteorder != "little":
        samples.byteswap()
    if len(samples) < 239600:
        raise SystemExit("音乐请至少提供20秒")
    energy = [
        math.sqrt(sum(x * x for x in samples[i : i + 400]) / 400)
        for i in range(0, len(samples), 400)
    ]
    for n in range(1, len(cuts) - 1):
        center = cuts[n]

        def strength(i, center=center):
            return max(0, energy[i] - sum(energy[i - 3 : i]) / 3) / (
                1 + abs(center - i) * 0.14
            )

        peak = max(range(center - 4, center + 5), key=strength)
        if strength(peak) > 40:
            cuts[n] = peak
    return cuts


def plan(brief, cuts, dest):
    lines = [
        "# " + brief["title"],
        brief["concept"],
        brief["sound"],
        "帧区间含入点、不含出点。每秒30帧。",
    ]
    data = []
    for idx, subject in enumerate(brief["shots"]):
        move = [
            "稳定低机位，保持弧顶",
            "缓慢前移，突出表面纹理",
            "侧向微移，近景与远景形成视差",
            "固定机位，让光影或风产生运动",
        ][idx % 4]
        next_cut = (
            "保持轮廓位置，切向" + brief["shots"][idx + 1]
            if idx < 29
            else brief["final"]
        )
        prompt = f"{brief['city']}，{subject}，{brief['palette']}。自然侧光，真实材质，16:9 横构图，上方留白，主体上缘在画面中线附近形成轻微凸弧，真实建筑保持垂直。{move}。无文字、无水印。"
        start, end = cuts[idx : idx + 2]
        data.append(
            {
                "id": idx + 1,
                "subject": subject,
                "start": start,
                "end": end,
                "prompt": prompt,
                "transition": next_cut,
            }
        )
        lines.extend(
            [f"## {idx + 1:02}　{subject}　{start}–{end} 帧", prompt, next_cut]
        )
    (dest / "board.md").write_text("\n\n".join(lines) + "\n", encoding="utf-8")
    (dest / "shots.json").write_text(
        json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    return data


def find_media(folder, n):
    if not folder:
        return None
    matches = [
        f
        for f in folder.glob(f"{n:02}.*")
        if f.suffix.lower()
        in {".jpg", ".jpeg", ".png", ".webp", ".mp4", ".mov", ".mkv"}
    ]
    if len(matches) > 1:
        raise SystemExit(f"镜头 {n} 存在多个候选，请保留一个")
    return matches[0] if matches else None


def illustrate(shots, folder):
    from PIL import Image

    folder.mkdir(parents=True, exist_ok=True)
    for item in shots:
        n = item["id"]
        if find_media(folder, n):
            continue
        payload = {
            "prompt": item["prompt"],
            "negative_prompt": "text, watermark, fisheye",
            "width": 1024,
            "height": 576,
            "steps": 24,
            "batch_size": 1,
            "seed": 8100 + n,
        }
        request = urllib.request.Request(
            "http://127.0.0.1:7860/sdapi/v1/txt2img",
            json.dumps(payload).encode(),
            {"Content-Type": "application/json"},
        )
        with urllib.request.urlopen(request, timeout=600) as response:
            encoded = json.load(response)["images"][0].split(",")[-1]
        tmp = folder / f".{n:02}.tmp"
        tmp.write_bytes(base64.b64decode(encoded))
        with Image.open(tmp) as img:
            img.verify()
        tmp.replace(folder / f"{n:02}.png")


def render(args, brief, shots, cuts):
    from art import paint, score
    from PIL import Image, ImageOps

    files = [find_media(args.media, i) for i in range(1, 31)]
    if args.media and not all(files):
        raise SystemExit(
            "缺少素材编号 " + str([n + 1 for n, v in enumerate(files) if not v])
        )
    theme = CITIES.index(args.brief.stem) if args.brief.stem in CITIES else 10
    width, height = (3840, 2160) if args.uhd else (1920, 1080)
    with tempfile.TemporaryDirectory(dir=args.out) as tmp:
        tmp = Path(tmp)
        audio = args.music or tmp / "cue.wav"
        if not args.music:
            score(theme, cuts, audio)
        movie = tmp / "film.mp4"
        cmd = ffmpeg(
            "-f",
            "rawvideo",
            "-pix_fmt",
            "rgb24",
            "-s",
            f"{width}x{height}",
            "-r",
            30,
            "-i",
            "-",
            "-i",
            audio,
            "-map",
            "0:v",
            "-map",
            "1:a:0",
            "-t",
            20,
            "-filter_threads",
            1,
            "-c:v",
            args.encoder,
            "-threads",
            2,
            "-pix_fmt",
            "yuv420p",
        )
        cmd += (
            ["-b:v", "22M" if args.uhd else "7M"]
            if args.encoder == "h264_videotoolbox"
            else ["-preset", "veryfast", "-crf", "17"]
        )
        cmd += [
            "-af",
            "afade=t=out:st=19.4:d=0.6",
            "-c:a",
            "aac",
            "-movflags",
            "+faststart",
            str(movie),
        ]
        with subprocess.Popen(cmd, stdin=subprocess.PIPE) as enc:
            try:
                for i, (item, source) in enumerate(zip(shots, files)):
                    count = item["end"] - item["start"]
                    if not source:
                        still = paint(
                            theme,
                            i,
                            item["subject"],
                            brief["city"],
                            brief["tagline"],
                            brief["english"],
                        )
                        still = (
                            still.resize((width + width // 48, height))
                            if args.uhd
                            else still
                        )
                    elif source.suffix.lower() in {".mp4", ".mov", ".mkv"}:
                        filters = f"fps=30,scale={width}:{height}:force_original_aspect_ratio=increase,crop={width}:{height},tpad=stop_mode=clone:stop_duration=5"
                        decoder = ffmpeg(
                            "-threads",
                            1,
                            "-i",
                            source,
                            "-filter_threads",
                            1,
                            "-vf",
                            filters,
                            "-frames:v",
                            count,
                            "-pix_fmt",
                            "rgb24",
                            "-f",
                            "rawvideo",
                            "-",
                        )
                        with subprocess.Popen(decoder, stdout=subprocess.PIPE) as dec:
                            for n in range(count):
                                buf = dec.stdout.read(width * height * 3)
                                if len(buf) != width * height * 3:
                                    raise ValueError("视频无法读取 " + source.name)
                                frame = Image.frombytes("RGB", (width, height), buf)
                                label(frame, brief, args.language, i)
                                enc.stdin.write(frame.tobytes())
                            if dec.wait():
                                raise ValueError(source.name)
                        continue
                    else:
                        with Image.open(source) as img:
                            still = ImageOps.fit(
                                ImageOps.exif_transpose(img).convert("RGB"),
                                (width + width // 48, height),
                            )
                    for n in range(count):
                        x = round(width / 48 * (1 - (1 - n / count) ** 2))
                        if i % 2:
                            x = width // 48 - x
                        frame = still.crop((x, 0, x + width, height))
                        if source:
                            label(frame, brief, args.language, i)
                        enc.stdin.write(frame.tobytes())
            finally:
                enc.stdin.close()
            if enc.wait():
                raise SystemExit("视频编码失败")
        movie.replace(args.out / ("film.mp4" if args.media else "animatic.mp4"))


def label(frame, brief, lang, i):
    from art import font
    from PIL import ImageDraw

    if lang == "none" or i != 29:
        return
    cn = brief["tagline"]
    en = brief["english"]
    text = {"zh": cn, "en": en, "both": cn + "\n" + en}[lang]
    draw = ImageDraw.Draw(frame)
    size = frame.width // 26
    while (
        size > 12
        and max(draw.textlength(x, font=font(size)) for x in text.splitlines())
        > frame.width * 0.9
    ):
        size -= 2
    draw.multiline_text(
        (frame.width // 2, frame.height // 4),
        text,
        anchor="mm",
        align="center",
        fill="white",
        font=font(size),
        stroke_width=2,
        stroke_fill="#182732",
    )


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description="蚂蚁力量 · 城市宣传片工作台")
    cli.add_argument("brief", type=Path)
    cli.add_argument("--out", type=Path, required=True)
    cli.add_argument("--music", type=Path)
    cli.add_argument("--media", type=Path)
    cli.add_argument("--generate-local", action="store_true")
    cli.add_argument("--render", action="store_true")
    cli.add_argument("--uhd", action="store_true")
    cli.add_argument("--language", choices=["zh", "en", "both", "none"], default="both")
    cli.add_argument(
        "--encoder", choices=["libx264", "h264_videotoolbox"], default="libx264"
    )
    args = cli.parse_args()
    brief = check_brief(args.brief)
    args.out.mkdir(parents=True, exist_ok=True)
    cuts = beats(args.music)
    shots = plan(brief, cuts, args.out)
    if args.generate_local:
        args.media = args.media or args.out / "media"
        illustrate(shots, args.media)
    if args.render:
        render(args, brief, shots, cuts)
