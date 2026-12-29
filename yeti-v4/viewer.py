"""Assemble a standalone drag viewer from Blender's 72 camera frames."""

from pathlib import Path
from PIL import Image
import sys, io, base64, json


def encode(path):
    stream = io.BytesIO()
    with Image.open(path) as im:
        assert im.size == (560, 700)
        im.save(stream, "WEBP", quality=93)
    return "data:image/webp;base64," + base64.b64encode(stream.getvalue()).decode()


folder = Path(sys.argv[1])
frames = [encode(folder / f"{i:03}.png") for i in range(72)]
assert len(set(frames)) == 72
html = """<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Yeti V4 · 360°</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#10232e;color:#edfaff;font:15px system-ui;display:grid;place-items:center;min-height:100dvh}
main{width:min(100%,560px,calc((100dvh - 166px)*.8));min-width:min(320px,100%);padding:12px}
header,footer{display:flex;align-items:center;justify-content:space-between;gap:12px}
header{padding:0 2px 12px}strong{font-size:20px}output{font-variant-numeric:tabular-nums;color:#a9e4ff}
img{width:100%;aspect-ratio:4/5;display:block;touch-action:none;cursor:grab;border-radius:16px;user-select:none}img:active{cursor:grabbing}
input{width:100%;accent-color:#9ae0ff;cursor:pointer;min-height:30px;margin:5px 0}
button{border:0;border-radius:18px;color:inherit;background:#244354;cursor:pointer;font:inherit;padding:8px 14px}button:hover{background:#30576a}
#play{background:#a9e4ff;color:#0d2230;min-width:78px;font-weight:650}
p{margin:12px 0 0;text-align:center;font-size:13px;color:#b4ccd6}
</style><main><header><strong>Yeti V4</strong><output id="angle">0°</output></header>
<img id="toy" draggable="false" alt="White and blue articulated Yeti, rotating view">
<input id="scrub" type="range" min="0" max="71" value="0" aria-label="Turn the Yeti">
<footer><button id="play">Spin</button><button id="front">Front</button><button id="side">Side</button><button id="back">Back</button></footer>
<p>Drag to rotate or use the arrow keys</p></main>
<script>
const frames=DATA, get=id=>document.getElementById(id), toy=get('toy'), scrub=get('scrub'), play=get('play')
let i=0,timer=null,start
function show(n){i=(n%72+72)%72;toy.src=frames[i];scrub.value=i;get('angle').textContent=(5*i)+'°'}
function stop(){clearInterval(timer);timer=null;play.textContent='Spin'}
function spin(){timer=setInterval(()=>show(i+1),100);play.textContent='Pause'}
play.onclick=()=>timer?stop():spin()
for(const [key,n] of Object.entries({front:0,side:18,back:36}))get(key).onclick=()=>{stop();show(n)}
scrub.oninput=()=>{stop();show(+scrub.value)}
toy.onpointerdown=e=>{stop();start=[e.clientX,i];toy.setPointerCapture(e.pointerId)}
toy.onpointermove=e=>{if(toy.hasPointerCapture(e.pointerId))show(start[1]+Math.round((start[0]-e.clientX)*54/toy.clientWidth))}
document.onkeydown=e=>{if(['ArrowRight','ArrowLeft'].includes(e.key)){e.preventDefault();stop();show(i+(e.key==='ArrowLeft'?-1:1))}}
show(0);if(!matchMedia('(prefers-reduced-motion: reduce)').matches)spin()
</script></html>"""
Path("Yeti V4 360.html").write_text(html.replace("DATA", json.dumps(frames)))
