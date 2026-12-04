#!/usr/bin/env python3
"""BoA free lipsync test on Kaggle (2x T4): InfiniteTalk via ComfyUI + WanVideoWrapper, GGUF.
Usage in a Kaggle cell:
  !curl -sL https://raw.githubusercontent.com/belovedofallahkids/boa-render/main/kaggle/run_infinitetalk.py -o /kaggle/working/run_it.py && python /kaggle/working/run_it.py
Writes results to /kaggle/working/out/ and prints PROGRESS lines."""
import os, sys, subprocess, time, json, shutil, urllib.request

RAW = "https://raw.githubusercontent.com/belovedofallahkids/boa-render/main/"
ROOT = "/tmp/ComfyUI"
OUT = "/kaggle/working/out"
os.makedirs(OUT, exist_ok=True)
LOG = open(f"{OUT}/log.txt", "a")

def log(*a):
    s = time.strftime("%H:%M:%S ") + " ".join(str(x) for x in a)
    print("PROGRESS", s, flush=True); LOG.write(s + "\n"); LOG.flush()

def sh(cmd, check=True):
    log("$", cmd[:160])
    r = subprocess.run(cmd, shell=True, capture_output=True, text=True)
    if r.returncode != 0:
        log("ERR", r.stdout[-1500:], r.stderr[-2500:])
        if check: raise SystemExit(1)
    return r.stdout

# ---------- 1. ComfyUI + nodes ----------
if not os.path.exists(ROOT):
    sh(f"git clone -q --depth 1 https://github.com/comfyanonymous/ComfyUI {ROOT}")
    for repo in ["kijai/ComfyUI-WanVideoWrapper", "kijai/ComfyUI-KJNodes",
                 "Kosinkadink/ComfyUI-VideoHelperSuite", "city96/ComfyUI-GGUF"]:
        sh(f"git clone -q --depth 1 https://github.com/{repo} {ROOT}/custom_nodes/{repo.split('/')[1]}")
    sh(f"pip install -q -r {ROOT}/requirements.txt")
    for d in ["ComfyUI-WanVideoWrapper", "ComfyUI-KJNodes", "ComfyUI-VideoHelperSuite", "ComfyUI-GGUF"]:
        p = f"{ROOT}/custom_nodes/{d}/requirements.txt"
        if os.path.exists(p):
            sh(f"pip install -q -r {p}", check=False)
    sh("pip install -q gguf accelerate", check=False)
# transformers 5.x: Wav2Vec2Encoder ignores output_hidden_states -> hidden_states None.
# Keep the preinstalled (new) transformers/huggingface_hub (diffusers needs them) and patch the
# wrapper's wav2vec forward to collect the hidden states layer by layer (same math as transformers 4.x).
if not os.path.exists("/tmp/.boa_env_ok"):
    sh('pip install -q -U "transformers>=5" "huggingface_hub>=1"', check=False)
    open("/tmp/.boa_env_ok", "w").write("1")
wp = f"{ROOT}/custom_nodes/ComfyUI-WanVideoWrapper/multitalk/wav2vec2.py"
src = open(wp).read()
if "BOA_PATCH" not in src:
    a = src.index("        encoder_outputs = self.encoder(")
    b = src.index("        hidden_states = encoder_outputs[0]", a)
    patch = """        # BOA_PATCH: manual encoder pass that always returns all hidden states
        enc = self.encoder
        _hs = hidden_states
        if getattr(self.config, "do_stable_layer_norm", False):
            _hs = _hs + enc.pos_conv_embed(_hs)
            _all = []
            for layer in enc.layers:
                _all.append(_hs)
                _o = layer(_hs, attention_mask=None)
                _hs = _o[0] if isinstance(_o, (tuple, list)) else _o
            _hs = enc.layer_norm(_hs)
            _all.append(_hs)
        else:
            _hs = _hs + enc.pos_conv_embed(_hs)
            _hs = enc.layer_norm(_hs)
            _all = []
            for layer in enc.layers:
                _all.append(_hs)
                _o = layer(_hs, attention_mask=None)
                _hs = _o[0] if isinstance(_o, (tuple, list)) else _o
            _all.append(_hs)
        encoder_outputs = BaseModelOutput(last_hidden_state=_hs, hidden_states=tuple(_all), attentions=None)
"""
    src = src[:a] + patch + src[b:]
    if "BaseModelOutput" not in src.split("class Wav2Vec2Model")[0]:
        src = "from transformers.modeling_outputs import BaseModelOutput\n" + src
    open(wp, "w").write(src)
    log("patched wav2vec2.py")
log("transformers", subprocess.run("python -c 'import transformers;print(transformers.__version__)'", shell=True, capture_output=True, text=True).stdout.strip())
log("comfy ready")

# ---------- 2. models ----------
from huggingface_hub import hf_hub_download
M = f"{ROOT}/models"
FILES = [
    ("city96/Wan2.1-I2V-14B-480P-gguf", "wan2.1-i2v-14b-480p-Q4_K_M.gguf", "diffusion_models/WanVideo"),
    ("Kijai/WanVideo_comfy_GGUF", "InfiniteTalk/Wan2_1-InfiniteTalk_Single_Q8.gguf", "diffusion_models/WanVideo"),
    ("Kijai/WanVideo_comfy", "Wan2_1_VAE_bf16.safetensors", "vae/wanvideo"),
    ("Kijai/WanVideo_comfy", "umt5-xxl-enc-bf16.safetensors", "text_encoders"),
    ("Kijai/WanVideo_comfy", "Lightx2v/lightx2v_I2V_14B_480p_cfg_step_distill_rank64_bf16.safetensors", "loras/WanVideo"),
    ("Comfy-Org/Wan_2.1_ComfyUI_repackaged", "split_files/clip_vision/clip_vision_h.safetensors", "clip_vision"),
]
for repo, fn, sub in FILES:
    dst = f"{M}/{sub}"
    os.makedirs(dst, exist_ok=True)
    target = f"{dst}/{os.path.basename(fn) if sub != 'diffusion_models/WanVideo' or not fn.startswith('InfiniteTalk') else fn}"
    if os.path.exists(target):
        continue
    t0 = time.time()
    p = hf_hub_download(repo, fn, local_dir=f"/tmp/hf/{repo.replace('/', '_')}")
    os.makedirs(os.path.dirname(target), exist_ok=True)
    shutil.move(p, target)
    log("downloaded", fn, f"{os.path.getsize(target)/1e9:.1f}GB", f"{time.time()-t0:.0f}s")
sh("df -h /tmp | tail -1; free -g | head -2; nvidia-smi --query-gpu=name,memory.total --format=csv")

# ---------- 3. inputs ----------
INP = f"{ROOT}/input"
os.makedirs(INP, exist_ok=True)
SEED = 7
NEG_EYES = ", closed eyes, squinting, eyes shut, sleepy eyes, half-closed eyelids"
JOBS = [
    dict(name="it_ar_oma_s1a_v7s21", seed=21, acfg=2.0, ascale=1.0, image="render/free_lipsync_test/ar/oma_nohands.jpg",
         audio="render/free_lipsync_test/ar/oma_ar_s1a_pad04.wav", prompt="3D Pixar style animated cartoon. A kind grandmother with round glasses and a dusty-pink hijab sits calmly and speaks softly and warmly to her grandchildren, relaxed face, soft lips, small natural mouth movements, lips gently closed in pauses, eyes open with only quick natural blinks, hands resting still, cozy bedroom at night."),
    dict(name="it_ar_oma_s1a_v7s7", seed=7, acfg=2.0, ascale=1.0, image="render/free_lipsync_test/ar/oma_nohands.jpg",
         audio="render/free_lipsync_test/ar/oma_ar_s1a_pad04.wav", prompt="3D Pixar style animated cartoon. A kind grandmother with round glasses and a dusty-pink hijab sits calmly and speaks softly and warmly to her grandchildren, relaxed face, soft lips, small natural mouth movements, lips gently closed in pauses, eyes open with only quick natural blinks, hands resting still, cozy bedroom at night."),
]
# Optional queue override written on Kaggle by the production guardian (no commit needed):
if os.path.exists("/kaggle/working/jobs.json"):
    JOBS = json.load(open("/kaggle/working/jobs.json"))
    log("JOBS from /kaggle/working/jobs.json:", [j["name"] for j in JOBS])
for j in JOBS:
    for k in ("image", "audio"):
        fn = os.path.basename(j[k])
        if not os.path.exists(f"{INP}/{fn}"):
            urllib.request.urlretrieve(RAW + j[k], f"{INP}/{fn}")
        j[k + "_fn"] = fn
urllib.request.urlretrieve(RAW + "kaggle/wf_infinitetalk_ui.json", "/tmp/wf_ui.json")
urllib.request.urlretrieve(RAW + "kaggle/ui2api.py", "/tmp/ui2api.py")

# ---------- 4. start server ----------
subprocess.run("pkill -f 'main.py --listen 127.0.0.1 --port 8188'; sleep 3", shell=True)
srv = subprocess.Popen(f"cd {ROOT} && setsid nohup python main.py --listen 127.0.0.1 --port 8188 --disable-auto-launch > {OUT}/comfy_server.log 2>&1", shell=True)
for _ in range(180):
    try:
        urllib.request.urlopen("http://127.0.0.1:8188/object_info", timeout=5); break
    except Exception:
        time.sleep(5)
else:
    log("server did not start"); sh(f"tail -50 {OUT}/comfy_server.log", check=False); raise SystemExit(1)
log("server up")

sys.path.insert(0, "/tmp")
from ui2api import convert
ui = json.load(open("/tmp/wf_ui.json"))
info = json.load(urllib.request.urlopen("http://127.0.0.1:8188/object_info"))
api = convert(ui, info, [131])

def setin(nid, **kw):
    api[str(nid)]["inputs"].update(kw)

# rewire audio: skip vocal separator (clean TTS audio, no music)
api["194"]["inputs"]["audio_1"] = ["125", 0]
for k in ("301", "302", "300"):
    api.pop(k, None)
log("api nodes:", sorted((k, v["class_type"]) for k, v in api.items()))
setin(122, model="WanVideo/wan2.1-i2v-14b-480p-Q4_K_M.gguf", base_precision="fp16", quantization="disabled",
      load_device="offload_device", attention_mode="sdpa")
setin(120, model="WanVideo/InfiniteTalk/Wan2_1-InfiniteTalk_Single_Q8.gguf")
setin(129, model_name="wanvideo/Wan2_1_VAE_bf16.safetensors", precision="fp32")
setin(138, lora="WanVideo/lightx2v_I2V_14B_480p_cfg_step_distill_rank64_bf16.safetensors")
setin(134, blocks_to_swap=30)
setin(241, model_name="umt5-xxl-enc-bf16.safetensors", precision="bf16", device="gpu")
setin(281, width=832, height=480)
for k in list(api):
    if api[k]["class_type"] == "INTConstant" and api[k]["inputs"].get("value") == 640:
        pass
api_tpl = json.dumps(api)

def run(job):
    a = json.loads(api_tpl)
    a["284"]["inputs"]["image"] = job["image_fn"]
    a["125"]["inputs"]["audio"] = job["audio_fn"]
    a["241"]["inputs"]["positive_prompt"] = job["prompt"]
    a["241"]["inputs"]["negative_prompt"] = (a["241"]["inputs"].get("negative_prompt") or "") + ", wide grin, big toothy smile, exaggerated mouth, deformed mouth, extra teeth" + job.get("neg_extra", "")
    a["131"]["inputs"]["filename_prefix"] = job["name"]
    dur = float(subprocess.run(f"ffprobe -v quiet -show_entries format=duration -of csv=p=0 {INP}/{job['audio_fn']}", shell=True, capture_output=True, text=True).stdout.strip())
    import math
    nf = 4 * math.ceil(dur * 25 / 4) + 1
    for k, v in a.items():
        if v["class_type"] == "INTConstant" and k == "270":
            v["inputs"]["value"] = nf
        if v["class_type"] == "WanVideoImageToVideoMultiTalk":
            v["inputs"]["frame_window_size"] = nf  # one window only (no second pass)
            v["inputs"]["force_offload"] = True
        if v["class_type"] == "MultiTalkWav2VecEmbeds":
            v["inputs"]["audio_cfg_scale"] = job.get("acfg", 4.0)  # owner protocol default 4
            v["inputs"]["audio_scale"] = job.get("ascale", 1.0)
        if v["class_type"] == "WanVideoSampler":
            v["inputs"]["seed"] = job.get("seed", SEED)
            if "steps" in job: v["inputs"]["steps"] = job["steps"]
            if "shift" in job: v["inputs"]["shift"] = job["shift"]
    log(job["name"], "audio", round(dur, 2), "s -> frames", nf, "seed", job.get("seed", SEED), "audio_cfg", job.get("acfg", 4.0), "audio_scale", job.get("ascale", 1.0), "lora lightx2v (no FusionX)")
    # width/height constants feeding the resize node
    for k, v in a.items():
        if v["class_type"] == "ImageResizeKJv2":
            v["inputs"]["width"], v["inputs"]["height"] = 832, 480
    json.dump(a, open(f"{OUT}/{job['name']}_api.json", "w"), indent=1)
    req = urllib.request.Request("http://127.0.0.1:8188/prompt", data=json.dumps({"prompt": a}).encode(),
                                 headers={"Content-Type": "application/json"})
    try:
        pid = json.load(urllib.request.urlopen(req))["prompt_id"]
    except urllib.error.HTTPError as e:
        log("queue error", e.read().decode()[:3000]); return
    t0 = time.time(); log("queued", job["name"], pid)
    while True:
        time.sleep(20)
        h = json.load(urllib.request.urlopen(f"http://127.0.0.1:8188/history/{pid}"))
        if pid in h:
            st = h[pid].get("status", {})
            if st.get("status_str") == "error":
                log("FAILED", job["name"], json.dumps(st.get("messages", []))[-3000:]); return
            log("done", job["name"], f"{time.time()-t0:.0f}s")
            break
        if time.time() - t0 > 3 * 3600:
            log("timeout", job["name"]); return
        if int(time.time() - t0) % 300 < 20:
            log(subprocess.run(f"tail -c 400 {OUT}/comfy_server.log | tr '\\r' '\\n' | tail -2; free -g | sed -n 2p; nvidia-smi --query-gpu=memory.used --format=csv,noheader", shell=True, capture_output=True, text=True).stdout)
    for d in (f"{ROOT}/output", f"{ROOT}/temp"):  # VHS saves to temp when save_output is off
      for f in sorted(os.listdir(d)) if os.path.isdir(d) else []:
        if f.startswith(job["name"]) and f.endswith(".mp4"):
            shutil.copy(f"{d}/{f}", f"{OUT}/{f}")
            sh(f"ffmpeg -v quiet -y -i {OUT}/{f} -vf fps=3,scale=320:-1,tile=8x2 -frames:v 1 {OUT}/{f}.jpg", check=False)
            log("saved", f, f"{os.path.getsize(f'{OUT}/{f}')/1e6:.1f}MB")

for j in JOBS:
    run(j)
log("ALL DONE")
srv.terminate()
