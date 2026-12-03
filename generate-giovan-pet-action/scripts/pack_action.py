#!/usr/bin/env python3
"""Pack already generated transparent frames into one desktop-pet action."""
import argparse
import base64
import io
import re
from pathlib import Path

from PIL import Image

MIB = 1024 * 1024


def transparent_png(path, expected=None):
    with Image.open(path) as image:
        if image.format != "PNG" or image.n_frames != 1:
            raise ValueError(f"{path.name}: 需要单帧 PNG")
        if not all(1 <= n <= 512 for n in image.size) or (expected and image.size != expected):
            raise ValueError(f"{path.name}: 画布 {image.size} 与参考尺寸不匹配")
        rgba = image.convert("RGBA")
        low, high = rgba.getchannel("A").getextrema()
        if low != 0 or high == 0:
            raise ValueError(f"{path.name}: 要有透明区域和可见角色")
        return rgba


def pack(ref_path, frames_path, output, interval):
    if not 40 <= interval <= 1000 or output.suffix.lower() != ".webp":
        raise ValueError("输出须为 .webp，帧间隔须为 40–1000 ms")
    ref = transparent_png(ref_path)
    w, h = ref.size
    files = {}
    for frame in frames_path.iterdir():
        if frame.suffix.lower() != ".png":
            continue
        match = re.fullmatch(r"(?:frame[-_])?([0-9]{1,4})", frame.stem, re.I)
        if not match or int(match[1]) in files:
            raise ValueError(f"无法确定帧序或帧编号重复：{frame.name}")
        files[int(match[1])] = frame
    count = len(files)
    sequence = sorted(files)
    if not 1 <= count <= 60 or sequence != list(range(sequence[0], sequence[0] + count)):
        raise ValueError("需要 1–60 张连续编号的帧")
    if w * h * count > 12 * MIB or w * count > 16383:
        raise ValueError("单行图集超过总像素或 WebP 行宽限制")
    sheet = Image.new("RGBA", (w * count, h))
    for i, key in enumerate(sequence):
        sheet.paste(transparent_png(files[key], ref.size), (i * w, 0))
    data = io.BytesIO()
    sheet.save(data, format="WEBP", lossless=True, exact=True, method=6)
    webp = data.getvalue()
    if len(webp) > 8 * MIB:
        raise ValueError("无损 WebP 超过 8 MiB，请优化帧数或透明像素，不要缩小角色")
    with Image.open(io.BytesIO(webp)) as unpacked:
        if unpacked.format != "WEBP" or unpacked.n_frames != 1 or unpacked.size != sheet.size:
            raise ValueError("生成结果不是预期的静态 WebP")
        if unpacked.convert("RGBA").tobytes() != sheet.tobytes():
            raise ValueError("WebP 回读颜色或 Alpha 不一致")
    ref_bytes = io.BytesIO()
    ref.save(ref_bytes, format="PNG")
    reference_url = base64.b64encode(ref_bytes.getvalue()).decode("ascii")
    sheet_url = base64.b64encode(webp).decode("ascii")
    html = f"""<!doctype html><html lang="zh-CN"><meta charset="utf-8"><title>待机与动作对照</title>
<style>body{{font:16px system-ui;margin:24px}}section{{display:inline-block;padding:20px;border-radius:10px;margin:6px;background:#eee}}section+section{{background:#25252c;color:#fff}}canvas{{display:block;margin-top:8px}}</style>
<h1>待机与动作对照</h1><p>{w}×{h} · {count} 帧 · {interval} ms</p>
<section>浅底<canvas width="{w}" height="{h}"></canvas></section>
<section>深底<canvas width="{w}" height="{h}"></canvas></section>
<script>
const w={w},h={h},n={count},ms={interval}, canvases=[...document.querySelectorAll("canvas")];
const assets=["data:image/png;base64,{reference_url}","data:image/webp;base64,{sheet_url}"].map(url=>new Promise((resolve,reject)=>{{const image=new Image();image.onload=()=>resolve(image);image.onerror=reject;image.src=url}}));
Promise.all(assets).then(([idle,sheet])=>{{
  const contexts=canvases.map(x=>x.getContext("2d")), start=performance.now();
  function step(time){{const t=(time-start)%(n*ms+1200);const i=Math.floor((t-600)/ms);
    for(const ctx of contexts){{ctx.clearRect(0,0,w,h);if(i<0||i>=n)ctx.drawImage(idle,0,0);else ctx.drawImage(sheet,i*w,0,w,h,0,0,w,h);}}
    requestAnimationFrame(step);
  }}requestAnimationFrame(step);
}}).catch(()=>{{document.body.append("预览解码失败")}})
</script></html>"""
    preview = output.with_name(output.stem + "-preview.html")
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("xb") as stream:
        stream.write(webp)
    try:
        with preview.open("x", encoding="utf-8") as stream:
            stream.write(html)
    except Exception:
        output.unlink()
        raise
    print(f"{output}: {sheet.width}×{sheet.height}, {count} 帧, {interval} ms, {len(webp)} bytes")
    print(preview)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("reference", type=Path)
    parser.add_argument("frames", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--frame-ms", type=int, default=110)
    args = parser.parse_args()
    try:
        pack(args.reference, args.frames, args.output, args.frame_ms)
    except (ValueError, OSError) as error:
        parser.exit(2, f"{error}\n")


if __name__ == "__main__":
    main()
