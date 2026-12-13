# Gera variações de boca da braba.png com Nano Banana e monta o-queee-falando.gif (boca sincronizada com "o queee?").
import base64, mimetypes, os, sys, requests
from PIL import Image, ImageChops
D = os.path.dirname(os.path.abspath(__file__))
KEY = os.environ.get("GEMINI_API_KEY") or sys.exit("GEMINI_API_KEY vazia")
BASE = os.path.join(D, "braba.png")
KEEP = ("Edit ONLY her mouth and jaw. Keep EVERYTHING else pixel-identical: same framing, head position and size, "
        "eyes, frowning eyebrows, hair, skin, necklace, top, dark background and the pink caption. ")
MOUTHS = {"fechada": "Lips pressed tightly together in anger, mouth closed.",
          "o": "Mouth forming a round 'O' vowel, lips rounded and pushed forward, as if saying 'ooo'.",
          "repouso": "Lips relaxed and slightly parted, still angry, natural resting mouth just before speaking.",
          "oaberto": "Jaw dropped and mouth wide open in a tall oval, as if saying an open Portuguese 'ó' sound loudly.",
          "e": "Mouth wide and stretched sideways saying 'eee', teeth visible, as if shouting 'queee'."}
LEGENDA = ("Change ONLY the caption: the first letter must be a lowercase 'o', so the text reads exactly 'o queee?' "
           "(all lowercase), same bold rounded pink font with white outline, same size and position. "
           "Keep everything else pixel-identical.")
def gerar(nome, pedido):
    out = os.path.join(D, f"boca-{nome}.png")
    if os.path.exists(out): return out  # não paga de novo
    body = {"model": "gemini-nano-banana-3",
            "input": [{"type": "text", "text": KEEP + pedido},
                      {"type": "image", "mime_type": "image/png", "data": base64.b64encode(open(BASE, "rb").read()).decode()}],
            "response_format": {"type": "image", "aspect_ratio": "4:5", "image_size": "2K", "mime_type": "image/png"}}
    r = requests.post("https://generativelanguage.googleapis.com/v1beta/interactions",
                      headers={"x-goog-api-key": KEY}, json=body, timeout=300)
    if not r.ok: sys.exit(f"{nome}: {r.status_code} {r.text[:500]}")
    imgs = []
    def walk(o):  # shortcut: mesmo extrator do gerar.py
        if isinstance(o, dict):
            if isinstance(o.get("data"), str) and len(o["data"]) > 1000: imgs.append(o["data"])
            for v in o.values(): walk(v)
        elif isinstance(o, list):
            for v in o: walk(v)
    walk(r.json())
    if not imgs: sys.exit(f"{nome}: sem imagem")
    open(out, "wb").write(base64.b64decode(imgs[-1])); print("salvo", out); return out

if __name__ == "__main__":
    for n, p in MOUTHS.items(): gerar(n, p)
    legenda = gerar("legenda", LEGENDA)  # shortcut: reusa gerar(); o arquivo sai como boca-legenda.png

    # GIF: só a região boca/queixo muda (máscara suave), para o resto não piscar
    from PIL import ImageDraw, ImageFilter
    W, H = 480, 600
    base = Image.open(BASE).convert("RGB").resize((W, H))
    # cola só a faixa da legenda nova (o minúsculo) sobre a base, para as bocas continuarem alinhadas
    ml = Image.new("L", (W, H)); ImageDraw.Draw(ml).rectangle((0, int(H*.82), W, H), fill=255)
    base = Image.composite(Image.open(legenda).convert("RGB").resize((W, H)), base, ml.filter(ImageFilter.GaussianBlur(6)))
    m = Image.new("L", (W, H)); ImageDraw.Draw(m).ellipse((int(W*.30), int(H*.53), int(W*.70), int(H*.78)), fill=255)
    m = m.filter(ImageFilter.GaussianBlur(14))
    boca = {"aberta": base}
    for n in MOUTHS: boca[n] = Image.composite(Image.open(os.path.join(D, f"boca-{n}.png")).convert("RGB").resize((W, H)), base, m)
    # "o queee?" falado "u kêêê?": repouso / u (lábios em bico) / k / eee / grito / repouso, com 1 quadro de mistura
    roteiro = [("repouso", 4), ("o", 6), ("repouso", 1), ("e", 6), ("aberta", 4), ("repouso", 6)]
    seq = []
    for k, (n, q) in enumerate(roteiro):
        if k: seq.append(Image.blend(boca[roteiro[k-1][0]], boca[n], .5))
        seq += [boca[n]] * q
    grito = sum(q + 1 for _, q in roteiro[:4])  # primeiro quadro do grito
    tremida = {grito: (-6, 0), grito+1: (6, 2), grito+2: (-4, -2), grito+3: (4, 0)}
    frames = []
    for i, b in enumerate(seq):
        f = Image.new("RGB", (W, H), (13, 17, 23)); dx, dy = tremida.get(i, (0, 0))
        f.paste(b, (dx, dy)); frames.append(f)
    g = os.path.join(D, "o-queee-falando.gif")
    frames[0].save(g, save_all=True, append_images=frames[1:], duration=170, loop=0, optimize=True)
    assert Image.open(g).n_frames > 1; print("gif", g, len(frames), "quadros")
