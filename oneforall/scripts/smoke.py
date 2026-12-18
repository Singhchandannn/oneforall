"""Exercise both page formats with Chromium and FFmpeg on local, temporary files."""
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[1]
CLI = ["node", str(ROOT / "scripts/oneforall.mjs")]
ENV = dict(os.environ, ONEFORALL_PYTHON=sys.executable, ONEFORALL_FETCH="0", PYTHONDONTWRITEBYTECODE="1")


def run(*args):
    subprocess.run(list(map(str, args)), check=True, env=ENV, timeout=180)


def info(path):
    return json.loads(subprocess.check_output([
        "ffprobe", "-v", "error", "-show_entries", "stream=codec_name,width,height,nb_frames",
        "-of", "json", str(path)]))["streams"]


def main():
    with TemporaryDirectory(prefix="oneforall check ") as folder:
        tmp = Path(folder)
        film = tmp / "film"
        run(*CLI, "init", film, "--portrait", "--style", "blueprint")
        run(*CLI, "events", film, "--out", tmp / "events.json")
        events = json.loads((tmp / "events.json").read_text(encoding="utf8"))
        assert events["dur"] == 3.6 and len(events["ev"]) == 3
        video = tmp / "draft.mp4"
        run(*CLI, "render", film, "--out", video, "--scale", ".25", "--fps", "10",
            "--samples-min", "2", "--samples-max", "4", "--workers", "1")
        stream = info(video)[0]
        assert [stream["width"], stream["height"], int(stream["nb_frames"])] == [270, 480, 36]
        meta = json.loads(video.with_suffix(".render.json").read_text(encoding="utf8"))
        assert meta["read_ok"] and meta["samples"] == "adaptive"
        cut = tmp / "cut.html"
        cut.write_text("""<!doctype html><meta charset="utf-8"><body style="margin:0;height:100vh">
<script>
window.__meta={dur:1,w:320,h:180,cuts:[.5]};
window.__ready=document.fonts.ready;
window.__seek=async t=>{document.body.style.background=t<.5?'#f00':'#00f'};
window.__events=()=>[{t:.5,kind:'cut'}];
</script>""", encoding="utf8")
        run("ffmpeg", "-v", "error", "-f", "lavfi", "-i", "sine=frequency=240:duration=1", tmp / "tone.wav")
        result = tmp / "cut.mp4"
        run(*CLI, "render", cut, "--out", result, "--sfx", tmp / "tone.wav", "--workers", "1",
            "--shutter", "360", "--samples", "4", "--fps", "12")
        assert [s["codec_name"] for s in info(result)] == ["h264", "aac"]
        frames = subprocess.check_output(["ffmpeg", "-v", "error", "-i", str(result), "-vf", "scale=2:2",
                                          "-pix_fmt", "rgb24", "-vcodec", "rawvideo", "-f", "rawvideo", "-"])
        assert len(frames) == 12 * 12
        for i in range(12):
            color = frames[12*i:12*i+3]
            assert color[0 if i < 6 else 2] > 240 and color[2 if i < 6 else 0] < 15, (i, color)
        print("PASS | events, portrait, adaptive sampling, still hold, H.264 + AAC, frame-accurate cut")


if __name__ == "__main__":
    main()
