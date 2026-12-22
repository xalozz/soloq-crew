"""Separa cada ilustración en capas con FLUX.2 klein en local: silueta del campeón (-m), fondo sin él (-f) y relieve (-r).
Uso: python capas.py <carpeta de jpg> <salida> [nombres...]"""
import os
import sys
from pathlib import Path

os.environ.setdefault("HF_HOME", r"D:\ia\hf"); os.environ["HF_HUB_OFFLINE"] = "1"
import torch
from diffusers import Flux2KleinPipeline
from PIL import Image

ent, sal = Path(sys.argv[1]), Path(sys.argv[2]); sal.mkdir(exist_ok=True)
pipe = Flux2KleinPipeline.from_pretrained("black-forest-labs/FLUX.2-klein-4B", torch_dtype=torch.bfloat16)
(pipe.to("cuda") if torch.cuda.mem_get_info()[0] > 19e9 else pipe.enable_model_cpu_offload())
PIDE = {
    "m": "Turn this image into a pure black and white segmentation mask. The main character, with its weapon, hair and clothes, is a solid flat pure white silhouette. "
         "Everything else, all the background, is solid pure black. Keep exactly the same position, size and outline. No shading, no gray, no details",
    "f": "Remove the main character and its weapon completely from this image. Keep only the empty background scenery, continue the environment behind where the character was. "
         "Same painting style, same lighting, same colors, no people, no creatures",
    "r": "Convert this image into a depth map: grayscale only, smooth gradients, objects closest to the camera pure white, far background pure black, "
         "exactly the same composition, silhouettes and positions, no texture, no text",
}
for f in sorted(ent.glob("*.jpg")):
    if len(sys.argv) > 3 and f.stem not in sys.argv[3:]:
        continue
    im = Image.open(f).convert("RGB").resize((1216, 720), Image.LANCZOS)
    for k, p in PIDE.items():
        o = sal / f"{f.stem}-{k}.{'jpg' if k == 'f' else 'png'}"
        if o.exists():
            continue
        x = pipe(prompt=p, image=im, width=1216, height=720, num_inference_steps=4, guidance_scale=1.0, generator=torch.Generator("cpu").manual_seed(3)).images[0]
        (x if k == "f" else x.convert("L")).save(o, quality=94)
    print(f.stem, flush=True)
