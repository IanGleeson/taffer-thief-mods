"""Restyle an image with Qwen-Image-Edit-2511 (+Lightning 4-step LoRA) through the local ComfyUI API.
python comfy_edit.py <input.png> <style_ref.png> <out.png> "<prompt>" [seed] [steps] [megapixels]"""
import json, sys, time, urllib.request, uuid, os

URL = 'http://127.0.0.1:8188'
DENOISE = float(os.environ.get('DENOISE', '1.0'))


def upload(path):
    bnd = uuid.uuid4().hex
    name = os.path.basename(path)
    body = (f'--{bnd}\r\nContent-Disposition: form-data; name="image"; filename="{name}"\r\nContent-Type: image/png\r\n\r\n').encode()
    body += open(path, 'rb').read() + f'\r\n--{bnd}\r\nContent-Disposition: form-data; name="overwrite"\r\n\r\ntrue\r\n--{bnd}--\r\n'.encode()
    req = urllib.request.Request(URL + '/upload/image', body, {'Content-Type': f'multipart/form-data; boundary={bnd}'})
    return json.load(urllib.request.urlopen(req))['name']


def run(inp, ref, out, prompt, seed=1, steps=4, mp=1.6):
    a, b = upload(inp), upload(ref)
    g = {
        '1': {'class_type': 'UNETLoader', 'inputs': {'unet_name': 'qwen_image_edit_2511_fp8mixed.safetensors', 'weight_dtype': 'default'}},
        '2': {'class_type': 'LoraLoaderModelOnly', 'inputs': {'model': ['1', 0], 'lora_name': 'Qwen-Image-Edit-2511-Lightning-4steps-V1.0-bf16.safetensors', 'strength_model': 1.0}},
        '3': {'class_type': 'ModelSamplingAuraFlow', 'inputs': {'model': ['2', 0], 'shift': 3.1}},
        '4': {'class_type': 'CLIPLoader', 'inputs': {'clip_name': 'qwen_2.5_vl_7b_fp8_scaled.safetensors', 'type': 'qwen_image', 'device': 'default'}},
        '5': {'class_type': 'VAELoader', 'inputs': {'vae_name': 'qwen_image_vae.safetensors'}},
        '6': {'class_type': 'LoadImage', 'inputs': {'image': a}},
        '7': {'class_type': 'LoadImage', 'inputs': {'image': b}},
        '8': {'class_type': 'ImageScaleToTotalPixels', 'inputs': {'image': ['6', 0], 'upscale_method': 'lanczos', 'megapixels': mp, 'resolution_steps': 16}},
        '9': {'class_type': 'ImageScaleToTotalPixels', 'inputs': {'image': ['7', 0], 'upscale_method': 'lanczos', 'megapixels': 1.0, 'resolution_steps': 16}},
        '10': {'class_type': 'TextEncodeQwenImageEditPlus', 'inputs': {'clip': ['4', 0], 'vae': ['5', 0], 'prompt': prompt, 'image1': ['8', 0], 'image2': ['9', 0]}},
        '11': {'class_type': 'TextEncodeQwenImageEditPlus', 'inputs': {'clip': ['4', 0], 'vae': ['5', 0], 'prompt': '', 'image1': ['8', 0], 'image2': ['9', 0]}},
        '12': {'class_type': 'VAEEncode', 'inputs': {'pixels': ['8', 0], 'vae': ['5', 0]}},
        '13': {'class_type': 'KSampler', 'inputs': {'model': ['3', 0], 'positive': ['10', 0], 'negative': ['11', 0], 'latent_image': ['12', 0],
                                                    'seed': seed, 'steps': steps, 'cfg': 1.0, 'sampler_name': 'euler', 'scheduler': 'simple', 'denoise': DENOISE}},
        '14': {'class_type': 'VAEDecode', 'inputs': {'samples': ['13', 0], 'vae': ['5', 0]}},
        '15': {'class_type': 'SaveImage', 'inputs': {'images': ['14', 0], 'filename_prefix': 'tp_mapfrag'}},
    }
    req = urllib.request.Request(URL + '/prompt', json.dumps({'prompt': g}).encode(), {'Content-Type': 'application/json'})
    try:
        pid = json.load(urllib.request.urlopen(req))['prompt_id']
    except urllib.error.HTTPError as e:
        print(e.read().decode()[:3000]); raise
    t0 = time.time()
    while True:
        h = json.load(urllib.request.urlopen(f'{URL}/history/{pid}'))
        if pid in h:
            st = h[pid].get('status', {})
            if st.get('status_str') == 'error':
                print(json.dumps(st)[:3000]); sys.exit(1)
            outs = h[pid]['outputs']
            if outs:
                im = outs['15']['images'][0]
                q = f"{URL}/view?filename={im['filename']}&subfolder={im['subfolder']}&type={im['type']}"
                open(out, 'wb').write(urllib.request.urlopen(q).read())
                print('saved', out, '%.0fs' % (time.time() - t0)); return
        if time.time() - t0 > 900: sys.exit('timeout')
        time.sleep(2)


if __name__ == '__main__':
    a = sys.argv[1:]
    run(a[0], a[1], a[2], a[3], int(a[4]) if len(a) > 4 else 1, int(a[5]) if len(a) > 5 else 4, float(a[6]) if len(a) > 6 else 1.6)
