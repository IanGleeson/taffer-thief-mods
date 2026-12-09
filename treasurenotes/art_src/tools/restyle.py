"""Restyle game screenshots into ink drawings with Qwen-Image-Edit-2511 (+Lightning) via the local ComfyUI.
python restyle.py <id> [seed]   - uses JOBS[id]; writes pics/final/<id>.png (and pics/src/<id>.png = prepared input)
python restyle.py all"""
import os, sys, json, time, uuid, urllib.request
import numpy as np, cv2
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__))
SHOTS = os.path.join(HERE, 'cam', 'shots')
URL = 'http://127.0.0.1:8188'

STYLE = {
    'engraving': "Redraw this image as a detailed pen-and-ink engraving in dark sepia ink on plain off-white paper: fine outlines "
                 "and careful cross-hatching for the shadows, like an illustration in an old book. No colour.",
    'crude': "Redraw this image as a crude, hasty sketch made by an unskilled hand with a blunt pencil on plain off-white paper: "
             "wobbly uneven outlines, scribbled shading, clumsy proportions, a few smudges. No colour.",
    'technical': "Redraw this image as a precise architect's technical drawing in brown ink on plain off-white paper: clean ruled "
                 "outlines, thin construction lines, light hatching only, a few small dimension lines with arrowheads. No colour, no filled shading.",
    'charcoal': "Redraw this image as a rough charcoal sketch on plain off-white paper: soft smudged dark tones, loose heavy strokes, "
                "the lit parts left as bare paper. No colour.",
    'scribble': "Turn this into a hasty pen doodle on plain white paper, the kind a thief scrawls in ten seconds: about fifteen "
                "rough, wobbly, single pen lines for the main shapes only. No bricks, no texture, no shading, no hatching, no fine "
                "detail, lots of empty paper. Messy and unfinished. No colour.",
    'woodcut': "Redraw this image as a bold black-and-white woodcut print on plain off-white paper: heavy carved black lines, "
               "solid blacks, parallel gouge marks for the shading. No colour.",
}
KEEP = " Keep exactly the same scene, objects and viewpoint as the photo."
CUT = " Draw ONLY the {subj}, isolated in the middle of blank white paper. Leave out everything else: no walls, no floor, no room, no background."

# id: (shot file, style, cut-out subject or None, crop box in the 2560x1440 shot or None, brighten)
JOBS = {}


def prep(path, crop=None, bright=1.0):
    im = Image.open(path).convert('RGB')
    if crop: im = im.crop(crop)
    else: im = im.crop((0, 0, im.width, int(im.height * 0.92)))        # the HUD strip
    a = np.asarray(im).astype(np.float32) / 255
    lab = cv2.cvtColor((a * 255).astype(np.uint8), cv2.COLOR_RGB2LAB)
    lab[..., 0] = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8)).apply(lab[..., 0])
    a = cv2.cvtColor(lab, cv2.COLOR_LAB2RGB).astype(np.float32) / 255
    a = np.clip(a ** (1.0 / (1.0 + 0.6 * bright)), 0, 1)                  # lift the shadows
    return Image.fromarray((a * 255).astype(np.uint8))


def upload(path):
    bnd = uuid.uuid4().hex; name = os.path.basename(path)
    body = (f'--{bnd}\r\nContent-Disposition: form-data; name="image"; filename="{name}"\r\nContent-Type: image/png\r\n\r\n').encode()
    body += open(path, 'rb').read() + f'\r\n--{bnd}\r\nContent-Disposition: form-data; name="overwrite"\r\n\r\ntrue\r\n--{bnd}--\r\n'.encode()
    req = urllib.request.Request(URL + '/upload/image', body, {'Content-Type': f'multipart/form-data; boundary={bnd}'})
    return json.load(urllib.request.urlopen(req))['name']


def qwen(inp, out, prompt, seed=1, mp=1.2):
    a = upload(inp)
    g = {
        '1': {'class_type': 'UNETLoader', 'inputs': {'unet_name': 'qwen_image_edit_2511_fp8mixed.safetensors', 'weight_dtype': 'default'}},
        '2': {'class_type': 'LoraLoaderModelOnly', 'inputs': {'model': ['1', 0], 'lora_name': 'Qwen-Image-Edit-2511-Lightning-4steps-V1.0-bf16.safetensors', 'strength_model': 1.0}},
        '3': {'class_type': 'ModelSamplingAuraFlow', 'inputs': {'model': ['2', 0], 'shift': 3.1}},
        '4': {'class_type': 'CLIPLoader', 'inputs': {'clip_name': 'qwen_2.5_vl_7b_fp8_scaled.safetensors', 'type': 'qwen_image', 'device': 'default'}},
        '5': {'class_type': 'VAELoader', 'inputs': {'vae_name': 'qwen_image_vae.safetensors'}},
        '6': {'class_type': 'LoadImage', 'inputs': {'image': a}},
        '8': {'class_type': 'ImageScaleToTotalPixels', 'inputs': {'image': ['6', 0], 'upscale_method': 'lanczos', 'megapixels': mp, 'resolution_steps': 16}},
        '10': {'class_type': 'TextEncodeQwenImageEditPlus', 'inputs': {'clip': ['4', 0], 'vae': ['5', 0], 'prompt': prompt, 'image1': ['8', 0]}},
        '11': {'class_type': 'TextEncodeQwenImageEditPlus', 'inputs': {'clip': ['4', 0], 'vae': ['5', 0], 'prompt': '', 'image1': ['8', 0]}},
        '12': {'class_type': 'VAEEncode', 'inputs': {'pixels': ['8', 0], 'vae': ['5', 0]}},
        '13': {'class_type': 'KSampler', 'inputs': {'model': ['3', 0], 'positive': ['10', 0], 'negative': ['11', 0], 'latent_image': ['12', 0],
                                                    'seed': seed, 'steps': 4, 'cfg': 1.0, 'sampler_name': 'euler', 'scheduler': 'simple', 'denoise': 1.0}},
        '14': {'class_type': 'VAEDecode', 'inputs': {'samples': ['13', 0], 'vae': ['5', 0]}},
        '15': {'class_type': 'SaveImage', 'inputs': {'images': ['14', 0], 'filename_prefix': 'tp_tnote'}},
    }
    req = urllib.request.Request(URL + '/prompt', json.dumps({'prompt': g}).encode(), {'Content-Type': 'application/json'})
    try: pid = json.load(urllib.request.urlopen(req))['prompt_id']
    except urllib.error.HTTPError as e: print(e.read().decode()[:2000]); raise
    t0 = time.time()
    while True:
        h = json.load(urllib.request.urlopen(f'{URL}/history/{pid}'))
        if pid in h:
            st = h[pid].get('status', {})
            if st.get('status_str') == 'error': print(json.dumps(st)[:2000]); return False
            if h[pid]['outputs']:
                im = h[pid]['outputs']['15']['images'][0]
                q = f"{URL}/view?filename={im['filename']}&subfolder={im['subfolder']}&type={im['type']}"
                open(out, 'wb').write(urllib.request.urlopen(q).read()); print('saved', out, '%.0fs' % (time.time() - t0)); return True
        if time.time() - t0 > 900: return False
        time.sleep(1.5)


def job(i, seed=1, suffix=''):
    shot, style, subj, crop, bright = JOBS[i]
    os.makedirs(os.path.join(HERE, 'pics', 'src'), exist_ok=True); os.makedirs(os.path.join(HERE, 'pics', 'final'), exist_ok=True)
    src = os.path.join(HERE, 'pics', 'src', i + '.png')
    im = prep(os.path.join(SHOTS, shot), crop, bright)
    if style == 'scribble':      # hide the texture so there is nothing fine to copy
        from PIL import ImageFilter, ImageOps
        im = im.resize((im.width // 8, im.height // 8), Image.LANCZOS).filter(ImageFilter.MedianFilter(5))
        im = ImageOps.posterize(im, 3).resize((im.width * 8, im.height * 8), Image.BICUBIC).filter(ImageFilter.GaussianBlur(3))
    im.save(src)
    prompt = STYLE[style] + (CUT.format(subj=subj) if subj else KEEP)
    return qwen(src, os.path.join(HERE, 'pics', 'final', i + suffix + '.png'), prompt, seed)


if __name__ == '__main__':
    sys.path.insert(0, HERE)
    from jobs import JOBS as J
    JOBS.update(J)
    ids = list(JOBS) if sys.argv[1] == 'all' else sys.argv[1].split(',')
    seed = int(sys.argv[2]) if len(sys.argv) > 2 else 1
    for i in ids: job(i, seed)
