"""Text-to-image with Qwen-Image-2512 (+Lightning 4-step LoRA) through the local ComfyUI API.
python comfy_t2i.py <out.png> "<prompt>" [seed] [width] [height] [steps]"""
import json, sys, time, urllib.request

URL = 'http://127.0.0.1:8188'
NEG = 'photo, photograph, 3d render, colour, color, modern, text, letters, words, watermark, signature, frame, border'


def run(out, prompt, seed=1, w=1024, h=1024, steps=4):
    g = {
        '1': {'class_type': 'UNETLoader', 'inputs': {'unet_name': 'qwen_image_2512_fp8_e4m3fn.safetensors', 'weight_dtype': 'default'}},
        '2': {'class_type': 'LoraLoaderModelOnly', 'inputs': {'model': ['1', 0], 'lora_name': 'Qwen-Image-2512-Lightning-4steps-V1.0-bf16.safetensors', 'strength_model': 1.0}},
        '3': {'class_type': 'ModelSamplingAuraFlow', 'inputs': {'model': ['2', 0], 'shift': 3.1}},
        '4': {'class_type': 'CLIPLoader', 'inputs': {'clip_name': 'qwen_2.5_vl_7b_fp8_scaled.safetensors', 'type': 'qwen_image', 'device': 'default'}},
        '5': {'class_type': 'VAELoader', 'inputs': {'vae_name': 'qwen_image_vae.safetensors'}},
        '6': {'class_type': 'CLIPTextEncode', 'inputs': {'clip': ['4', 0], 'text': prompt}},
        '7': {'class_type': 'CLIPTextEncode', 'inputs': {'clip': ['4', 0], 'text': NEG}},
        '8': {'class_type': 'EmptySD3LatentImage', 'inputs': {'width': w, 'height': h, 'batch_size': 1}},
        '9': {'class_type': 'KSampler', 'inputs': {'model': ['3', 0], 'positive': ['6', 0], 'negative': ['7', 0], 'latent_image': ['8', 0],
                                                   'seed': seed, 'steps': steps, 'cfg': 1.0, 'sampler_name': 'euler', 'scheduler': 'simple', 'denoise': 1.0}},
        '10': {'class_type': 'VAEDecode', 'inputs': {'samples': ['9', 0], 'vae': ['5', 0]}},
        '11': {'class_type': 'SaveImage', 'inputs': {'images': ['10', 0], 'filename_prefix': 'tp_tnote'}},
    }
    req = urllib.request.Request(URL + '/prompt', json.dumps({'prompt': g}).encode(), {'Content-Type': 'application/json'})
    try:
        pid = json.load(urllib.request.urlopen(req))['prompt_id']
    except urllib.error.HTTPError as e:
        print(e.read().decode()[:3000]); raise
    t0 = time.time()
    while True:
        h_ = json.load(urllib.request.urlopen(f'{URL}/history/{pid}'))
        if pid in h_:
            st = h_[pid].get('status', {})
            if st.get('status_str') == 'error':
                print(json.dumps(st)[:3000]); sys.exit(1)
            outs = h_[pid]['outputs']
            if outs:
                im = outs['11']['images'][0]
                q = f"{URL}/view?filename={im['filename']}&subfolder={im['subfolder']}&type={im['type']}"
                open(out, 'wb').write(urllib.request.urlopen(q).read())
                print('saved', out, '%.0fs' % (time.time() - t0)); return
        if time.time() - t0 > 900: sys.exit('timeout')
        time.sleep(2)


if __name__ == '__main__':
    a = sys.argv[1:]
    run(a[0], a[1], int(a[2]) if len(a) > 2 else 1, int(a[3]) if len(a) > 3 else 1024, int(a[4]) if len(a) > 4 else 1024,
        int(a[5]) if len(a) > 5 else 4)
