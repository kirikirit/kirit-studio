"""Kirit Studio FrameClean: SDR video restoration and Lanczos resampling."""
import argparse
import json
import shutil
import subprocess
import tempfile
from pathlib import Path

PROFILES = {
    "off": [],
    "light": ["hqdn3d=1.2:1:2:1.5"],
    "balanced": ["hqdn3d=2:1.5:3:2", "deband=0.009:0.009:0.009:0.009:range=12"],
    "strong": ["hqdn3d=3:2:5:3", "deband=0.016:0.012:0.012:0.012:range=16"],
}

def probe(path):
    data = subprocess.check_output(["ffprobe","-v","error","-show_streams",
                                    "-of","json",str(path)])
    streams = json.loads(data)["streams"]
    video = next((s for s in streams if s["codec_type"]=="video"
                  and not s.get("disposition",{}).get("attached_pic")), None)
    if video is None:
        raise ValueError("Tidak ada trek video.")
    return video, any(s["codec_type"]=="audio" for s in streams)

def render(source, destination, target="1080", profile="balanced",
           flicker=False, detail=0.3, crf=17, preview=False):
    if not all(shutil.which(x) for x in ("ffmpeg","ffprobe")):
        raise RuntimeError("Pasang FFmpeg dan ffprobe terlebih dahulu.")
    src, out = Path(source).resolve(), Path(destination).absolute()
    if out.suffix.lower() != ".mp4" or out.exists():
        raise ValueError("Gunakan nama MP4 baru agar file lama tetap aman.")
    if not 0 <= detail <= 1 or not 12 <= crf <= 28:
        raise ValueError("Detail 0–1, CRF 12–28.")
    v, audio = probe(src)
    if v.get("color_transfer") in ("smpte2084","arib-std-b67") or any(
        "DOVI" in str(s) for s in v.get("side_data_list",[])):
        raise ValueError("HDR terdeteksi. Ekspor SDR dahulu.")
    chain = ["format=yuv420p"]
    if flicker:
        chain.append("deflicker=size=5:mode=am")
    chain.extend(PROFILES[profile])
    # Use display aspect after FFmpeg's automatic rotation. Round to even pixels.
    if target == "source":
        width, height = "iw*sar", "ih"
    elif target == "2x":
        width, height = "2*iw*sar", "2*ih"
    else:
        edge = int(target)
        if edge not in (720,1080,1440,2160):
            raise ValueError("Resolusi tidak tersedia.")
        width, height = f"{edge}*max(1,dar)", f"{edge}*max(1,1/dar)"
    chain += [f"scale='max(2,round(({width})/2)*2)':'max(2,round(({height})/2)*2)':flags=lanczos",
              "setsar=1"]
    if detail:
        chain.append(f"unsharp=5:5:{detail}:5:5:0")
    out.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=out.parent) as folder:
        tmp = Path(folder)/"render.mp4"
        cmd = ["ffmpeg","-nostdin","-v","error","-stats","-i",str(src)]
        if preview:
            cmd += ["-t","5"]
        cmd += ["-map",f"0:{v['index']}","-map","0:a:0?","-vf",",".join(chain),
                "-c:v","libx264","-threads","4","-preset","veryfast" if preview else "medium",
                "-crf",str(crf),"-pix_fmt","yuv420p","-c:a","aac","-b:a","192k",
                "-movflags","+faststart",str(tmp)]
        subprocess.run(cmd,check=True)
        result, has_sound = probe(tmp)
        if audio and not has_sound:
            raise RuntimeError("Trek audio hilang.")
        if out.exists():
            raise FileExistsError(out)
        tmp.rename(out)
    print(f"{out.name} · {result['width']} × {result['height']} · {out.stat().st_size/1e6:.2f} MB")
    return out

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source")
    parser.add_argument("destination")
    parser.add_argument("--target",choices=["source","2x","720","1080","1440","2160"],default="1080")
    parser.add_argument("--profile",choices=list(PROFILES),default="balanced")
    parser.add_argument("--flicker",action="store_true")
    parser.add_argument("--detail",type=float,default=0.3)
    parser.add_argument("--crf",type=int,default=17)
    parser.add_argument("--preview",action="store_true")
    render(**vars(parser.parse_args()))

if __name__ == "__main__":
    main()
