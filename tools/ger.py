#!/usr/bin/env python3
"""Renders the pictures of the game from tools/ger.glsl into desktop/art/game/*.webp, on the graphics chip of a headless Chrome.

    python tools/ger.py               everything
    python tools/ger.py goat bowls    only these
"""
import json, sys
from base64 import b64decode
from io import BytesIO
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from tests.browser import Chrome                            # noqa: E402

TARGET = ROOT / "desktop" / "art" / "game"
FINER = 2                                                   # rendered this much larger, then made smaller: smooth edges
SCENE = {"ger": 0, "goat": 1, "aaruul": 2, "bowl": 3}
PAGE = """
const made = {};
window.render = (scene, source, w, h, values) => {
  if (!made[scene]) {
    const canvas = document.createElement('canvas'), gl = canvas.getContext('webgl2', {preserveDrawingBuffer: true, premultipliedAlpha: true, antialias: false});
    const program = gl.createProgram();
    for (const [kind, text] of [[gl.VERTEX_SHADER, '#version 300 es\\nin vec2 p; void main() { gl_Position = vec4(p, 0, 1); }'],
        [gl.FRAGMENT_SHADER, `#version 300 es\\n#define SCENE ${scene}\\n` + source]]) {
      const shader = gl.createShader(kind);
      gl.shaderSource(shader, text); gl.compileShader(shader);
      if (!gl.getShaderParameter(shader, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(shader));
      gl.attachShader(program, shader);
    }
    gl.linkProgram(program);
    if (!gl.getProgramParameter(program, gl.LINK_STATUS)) throw new Error(gl.getProgramInfoLog(program));
    gl.useProgram(program);
    gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer());
    gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW);
    gl.enableVertexAttribArray(0); gl.vertexAttribPointer(gl.getAttribLocation(program, 'p'), 2, gl.FLOAT, false, 0, 0);
    gl.enable(gl.SCISSOR_TEST);
    made[scene] = {canvas, gl, program};
  }
  const {canvas, gl, program} = made[scene], tile = 256;
  canvas.width = w; canvas.height = h;
  gl.viewport(0, 0, w, h);
  gl.uniform2f(gl.getUniformLocation(program, 'size'), w, h);
  for (const [name, value] of Object.entries(values)) gl[name === 'walk' ? 'uniform1f' : 'uniform1i'](gl.getUniformLocation(program, name), value);
  for (let y = 0; y < h; y += tile) for (let x = 0; x < w; x += tile) { gl.scissor(x, y, tile, tile); gl.drawArrays(gl.TRIANGLES, 0, 3); gl.finish(); }
  return canvas.toDataURL('image/png').slice(22);
};
1"""


class Studio:
    def __init__(self):
        self.chrome, self.source = Chrome(), (ROOT / "tools" / "ger.glsl").read_text()
        self.chrome.js(PAGE)

    def __call__(self, scene, w, h, **values):
        shot = self.chrome.js(f"render({SCENE[scene]}, {json.dumps(self.source)}, {w * FINER}, {h * FINER}, {json.dumps(values)})")
        return Image.open(BytesIO(b64decode(shot))).convert("RGBA").resize((w, h), Image.LANCZOS)


def sheet(cells, columns):
    """Pictures of one size next to each other, line by line."""
    w, h = cells[0].size
    out = Image.new("RGBA", (w * columns, h * -(-len(cells) // columns)))
    for i, cell in enumerate(cells):
        out.paste(cell, (i % columns * w, i // columns * h))
    return out


def ger(render):
    """The ger three times; of the happy and the sad one only the corner where the two sit is kept."""
    calm, happy, sad = (render("ger", 1560, 840, mood=mood).convert("RGB") for mood in range(3))
    corner = (930, 210, 1560, 700)
    return {"ger": calm, "happy": happy.crop(corner), "sad": sad.crop(corner)}


PICTURES = {
    "ger": ger,
    "goat": lambda render: {"goat": sheet([render("goat", 520, 480, walk=i / 8) for i in range(8)], 4)},
    # one line per shape and flavour; plain, then the four patterns
    "aaruul": lambda render: {"aaruul": sheet([render("aaruul", 220, 180, shape=s, flavour=f, pattern=p) for s in range(3) for f in range(3) for p in range(5)], 5)},
    "bowls": lambda render: {"bowls": sheet([render("bowl", 160, 140, flavour=f) for f in range(3)], 3)},
}


def main(names):
    TARGET.mkdir(parents=True, exist_ok=True)
    render = Studio()
    try:
        for name in names or PICTURES:
            for file, image in PICTURES[name](render).items():
                target = TARGET / f"{file}.webp"
                image.save(target, quality=84, method=6)
                print(f"{target.relative_to(ROOT)}  {image.size}  {target.stat().st_size // 1024} KB")
    finally:
        render.chrome.close()


if __name__ == "__main__":
    main(sys.argv[1:])
