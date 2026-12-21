"""Photo faces for the cast (made ONCE, committed, reused in every episode so everybody always looks the same).
python3 faces.py [name ...]  -> cast/<name>.png (cut-out head with hair, transparent background) + cast/<name>_src.jpg"""
import os, sys
from PIL import Image, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from look import flux

BASE = ('passport photo, exactly front view, head and top of shoulders, looking straight into the camera, neutral deadpan expression, '
        'mouth closed, plain light grey studio background, even soft light, realistic photograph, sharp focus, ')
CAST = {
 'jens': 'German man 52 years old, short grey-brown hair with receding hairline, thick brown moustache, light stubble, tired eyes, plaid flannel shirt collar',
 'sabine': 'German woman 50 years old, short ash-blonde bob haircut, small gold earrings, unimpressed look, beige knitted cardigan collar',
 'lea': 'German teenage girl 17 years old, long straight dark brown hair, bored unimpressed face, hoodie',
 'oma': 'German grandmother 78 years old, short curly white permed hair, big round glasses, strict face, pearl necklace',
}

if __name__ == '__main__':
    from rembg import remove
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'cast'); os.makedirs(out, exist_ok=True)
    for name in (sys.argv[1:] or CAST):
        if os.path.exists(f'{out}/{name}.png') and not os.environ.get('FORCE'): continue
        im = flux(BASE + CAST[name])
        im.save(f'{out}/{name}_src.jpg', quality=92)
        cut = remove(im)                                   # person cut-out (head + hair + shoulders)
        a = cut.split()[3]; w, h = cut.size
        # keep only the head: cut at the chin line (rows below the neck get faded), crop to the alpha box
        bbox = a.getbbox(); cut = cut.crop(bbox)
        w, h = cut.size; cut = cut.crop((0, 0, w, int(h * 0.78)))
        al = cut.split()[3].filter(ImageFilter.GaussianBlur(1.2)); cut.putalpha(al)
        w, h = cut.size; top = cut.split()[3].crop((0, 0, w, int(h * 0.62))).getbbox()      # trim to the head width
        cut = cut.crop((max(0, top[0] - int(w * 0.02)), 0, min(w, top[2] + int(w * 0.02)), int(h * 0.9)))
        cut.save(f'{out}/{name}.png'); print('face', name, cut.size)
