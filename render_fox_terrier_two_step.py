"""Encode the HTML animation as MP4 with Node.js, @napi-rs/canvas and FFmpeg.

Install the Canvas package with npm install @napi-rs/canvas.
Run this script from the directory containing white_petal_two_step.html.
"""
import argparse
from pathlib import Path
import subprocess

# Run the same drawing code as the browser using a headless Canvas.
DRAW_FRAMES = r"""
const fs = require('node:fs');
const {createCanvas, Path2D} = require('@napi-rs/canvas');
const html = fs.readFileSync(process.argv[1], 'utf8');
const artwork = html.split('<script>')[1].split('const play=')[0];
const window = {};
const canvas = createCanvas(540, 960);
const document = {
  querySelector: () => canvas,
  createElement: () => createCanvas(1, 1),
};
new Function('document', 'window', 'Path2D', artwork)(document, window, Path2D);
if (process.argv[2] === 'preview') {
  window.render(11.36);
  fs.writeFileSync('two_step_preview.png', canvas.toBuffer('image/png'));
} else {
  for (let frame = 0; frame < 480; frame++) {
    window.render(frame / 30);
    const bytes = canvas.data();
    for (let offset = 0; offset < bytes.length;) {
      offset += fs.writeSync(1, bytes, offset);
    }
  }
}
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", default="fox_terrier_two_step.mp4")
    parser.add_argument("--preview", action="store_true")
    args = parser.parse_args()
    html = Path(__file__).with_name("white_petal_two_step.html").resolve()
    node = ["node", "-e", DRAW_FRAMES, str(html), "preview" if args.preview else "video"]
    if args.preview:
        subprocess.run(node, check=True)
        return
    ffmpeg = [
        "ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pixel_format", "rgba",
        "-video_size", "540x960", "-framerate", "30", "-i", "-",
        "-vf", "scale=1080:1920:flags=lanczos", "-c:v", "libx264", "-threads", "4",
        "-preset", "fast", "-crf", "18", "-pix_fmt", "yuv420p",
        "-movflags", "+faststart", args.output,
    ]
    with subprocess.Popen(node, stdout=subprocess.PIPE) as drawing:
        try:
            subprocess.run(ffmpeg, stdin=drawing.stdout, check=True)
        finally:
            drawing.stdout.close()
        if drawing.wait():
            raise RuntimeError("The canvas renderer did not finish.")


if __name__ == "__main__":
    main()
