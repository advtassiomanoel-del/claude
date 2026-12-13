# Gera a versão braba com Nano Banana e monta o GIF. Chave lida só do .env.
import base64, json, mimetypes, os, sys, requests
from dotenv import load_dotenv
from PIL import Image
load_dotenv(os.path.join(os.path.dirname(__file__), "..", ".env"))
KEY = os.environ.get("GEMINI_API_KEY")
if not KEY: sys.exit("GEMINI_API_KEY vazia no .env")
SRC, OUT = sys.argv[1], os.path.dirname(os.path.abspath(__file__))
PROMPT = ("Edit this meme photo. 1) Complete the top of the woman's head that is cut off: extend her short dark hair "
 "and forehead naturally so the whole head is visible, keeping the same dark background and cut-out sticker style. "
 "2) Change her expression to furious and indignant: frowning eyebrows pulled down, narrowed eyes, mouth open as if "
 "shouting 'what?!'. Keep her identity, skin, necklace and white top identical. "
 "3) Replace the caption text 'Você disse bolo?' with exactly 'o queee?' in the same bold rounded pink font with "
 "white outline, at the bottom. No other text.")
body = {"model": "gemini-nano-banana-3",
  "input": [{"type": "text", "text": PROMPT},
            {"type": "image", "mime_type": mimetypes.guess_type(SRC)[0], "data": base64.b64encode(open(SRC, "rb").read()).decode()}],
  "response_format": {"type": "image", "aspect_ratio": "4:5", "image_size": "2K", "mime_type": "image/png"}}
r = requests.post("https://generativelanguage.googleapis.com/v1beta/interactions",
                  headers={"x-goog-api-key": KEY}, json=body, timeout=300)
print("status", r.status_code)
if not r.ok: sys.exit(r.text[:2000])
imgs = []
def walk(o):  # shortcut: busca qualquer campo "data" base64 longo; ajustar se o formato da resposta mudar
    if isinstance(o, dict):
        if isinstance(o.get("data"), str) and len(o["data"]) > 1000: imgs.append(o["data"])
        for v in o.values(): walk(v)
    elif isinstance(o, list):
        for v in o: walk(v)
walk(r.json())
if not imgs: sys.exit("sem imagem: " + json.dumps(r.json())[:2000])
p = os.path.join(OUT, "braba.png"); open(p, "wb").write(base64.b64decode(imgs[-1])); print("salvo", p)

# GIF: zoom de entrada + tremida de raiva, em loop
im = Image.open(p).convert("RGB"); im.thumbnail((480, 600)); W, H = im.size
frames = []
for i in range(6):  # zoom-in rápido
    s = 0.85 + 0.15 * (i + 1) / 6
    bg = Image.new("RGB", (W, H), (13, 17, 23)); f = im.resize((int(W*s), int(H*s)))
    bg.paste(f, ((W-f.width)//2, (H-f.height)//2)); frames.append(bg)
for dx, dy in [(-8,0),(8,3),(-6,-3),(6,2),(-4,0),(4,-2),(0,0)] * 2:  # tremida
    bg = Image.new("RGB", (W, H), (13, 17, 23)); bg.paste(im.resize((int(W*1.04), int(H*1.04))), (dx-int(W*.02), dy-int(H*.02))); frames.append(bg)
frames += [im] * 8  # pausa
g = os.path.join(OUT, "o-queee.gif")
frames[0].save(g, save_all=True, append_images=frames[1:], duration=50, loop=0, optimize=True)
assert Image.open(g).n_frames > 1  # Pillow junta quadros iguais (pausa), então não bate com len(frames)
print("gif", g, len(frames), "quadros")
