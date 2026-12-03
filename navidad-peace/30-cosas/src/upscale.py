import sys, torch, numpy as np
from PIL import Image
from spandrel import ModelLoader
torch.set_num_threads(4)
m = ModelLoader().load_from_file('models/anime6b.pth').eval()
im = Image.open(sys.argv[1])
for i in range(im.n_frames):
    im.seek(i); f = np.asarray(im.convert('RGB')).astype(np.float32) / 255
    x = torch.from_numpy(f).permute(2, 0, 1)[None]
    with torch.no_grad(): y = m(x)[0].clamp(0, 1).permute(1, 2, 0).numpy()
    o = Image.fromarray((y * 255 + .5).astype(np.uint8))
    o = o.resize((1080, round(1080 * o.height / o.width)), Image.LANCZOS)
    top = (o.height - 1920) // 2; o = o.crop((0, top, 1080, top + 1920))
    o.save(f'up/k{i}.png'); print(i, o.size, flush=True)
