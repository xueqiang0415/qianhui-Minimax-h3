# -*- coding: utf-8 -*-
"""Build the AutoDL-ready MiniMax H3 workflows (UI + API formats).

模型路径约定（AutoDL，2026-08-16 实测固化）：
  diffusion_models/MiniMax/...   vae/MiniMax/...
  loras/<file>.safetensors       text_encoders/<file>.safetensors

换集群（如仙宫云 model_prefix=MiniMax-H3）时：
  python build_workflows.py --model-prefix MiniMax-H3 --lora-prefix MiniMax-H3
"""
import argparse
import json
import os

SAMPLE_PROMPT = (
    "integrated_multimodal_description: [Shot 1] Medium shot, 16:9. "
    "<Picture 1> is the young man's identity reference and <Picture 2> is the "
    "old woman's identity reference; the costume, face and proportions are "
    "copied exactly from the references. The man stands on the left and the "
    "woman sits on the right, facing each other; both stay in these screen "
    "positions for the whole shot, no teleporting, no clones, no extra people. "
    "The camera holds a gentle push-in. The man speaks his line with "
    "lip-synced mouth movement in the voice of <Audio 1>; the dialogue starts "
    "with the shot and ends inside the shot. "
    "overall_soundscape: <d>[Chinese] 娘，儿子回来了。</d> "
    "Quiet room ambience, one distant fire crackle, no music. "
    "non_diegetic_music: 无"
)


def make_api(model_prefix, lora_prefix, gen=None, prompt_text=None):
    """Return the ComfyUI API graph (for POST /prompt {"prompt": <this>})."""
    g = gen or {}
    images = ["character_a.png", "character_b.png", "scene_bg.png", "detail_ref.png"]
    audios = ["voice_a.wav", "voice_b.wav"]
    videos = []
    dur = int(g.get("duration", 10))
    length = dur * 24 + 3
    seed = int(g.get("seed", 20260818))

    def model(name):
        return model_prefix + "/" + name

    def lora(name):
        return (lora_prefix + "/" if lora_prefix else "") + name

    wf = {
        "182": {"class_type": "RandomNoise", "inputs": {"noise_seed": seed}},
        "232": {"class_type": "UNETLoader",
                "inputs": {"unet_name": model("minimax_h3_fl2va_pruned_int8_convrot.safetensors"),
                           "weight_dtype": "default"}},
        "231": {"class_type": "LoraLoaderModelOnly",
                "inputs": {"model": ["232", 0],
                           "lora_name": lora("minimax_h3_fl2v_turbo_8step_v1.0_comfyui_bf16.safetensors"),
                           "strength_model": g.get("lora_strength", 1.0)}},
        "233": {"class_type": "CLIPLoader",
                "inputs": {"clip_name": "qwen3vl_32b_minimax_h3_nvfp4_awq.safetensors",
                           "type": "minimax", "device": "default"}},
        "234": {"class_type": "VAELoader",
                "inputs": {"vae_name": model("minimax_h3_video_vae_fp16.safetensors")}},
        "235": {"class_type": "VAELoader",
                "inputs": {"vae_name": model("minimax_h3_audio_vae_fp32.safetensors")}},
        "209": {"class_type": "PrimitiveStringMultiline",
                "inputs": {"value": prompt_text or SAMPLE_PROMPT}},
    }
    for i, img in enumerate(images):
        wf[str(1000 + i)] = {"class_type": "LoadImage", "inputs": {"image": img}}
    for i, aud in enumerate(audios):
        wf[str(2000 + i)] = {"class_type": "LoadAudio", "inputs": {"audio": aud}}
    for i, vid in enumerate(videos):
        wf[str(3000 + i)] = {"class_type": "LoadVideo", "inputs": {
            "video": vid, "force_rate": 0, "force_size": "Disabled",
            "custom_width": 512, "custom_height": 512, "frame_load_cap": 0,
            "skip_first_frames": 0, "select_every_nth": 1,
            "single_image": 0, "absolute_path": False}}

    ref_node = {
        "clip": ["233", 0], "vae": ["234", 0], "audio_vae": ["235", 0],
        "prompt": ["209", 0],
        "width": g.get("width", 1280), "height": g.get("height", 720),
        "length": length, "ref_image_size": "match",
    }
    for i in range(len(images)):
        ref_node["ref_images.ref_image_%d" % i] = [str(1000 + i), 0]
    for i in range(len(audios)):
        ref_node["ref_audios.ref_audio_%d" % i] = [str(2000 + i), 0]
    for i in range(len(videos)):
        ref_node["ref_videos.ref_video_%d" % i] = [str(3000 + i), 0]
    wf["167"] = {"class_type": "MiniMaxH3ReferenceToVideo", "inputs": ref_node}

    if g.get("sampler") == "expt8":
        wf["230"] = {"class_type": "MiniMaxH3MemoryEfficientSageAttentionPatch",
                     "inputs": {"model": ["231", 0]}}
        wf["241"] = {"class_type": "MiniMaxH3MultiRateSamplerEXPT8",
                     "inputs": {"model": ["230", 0], "av_latent": ["167", 1],
                                "video_steps": g.get("video_steps", 8),
                                "audio_steps": g.get("audio_steps", 8),
                                "shift_video": g.get("shift_video", 12),
                                "shift_audio": g.get("shift_audio", 3)}}
        wf["183"] = {"class_type": "BasicGuider",
                     "inputs": {"model": ["241", 0], "conditioning": ["167", 0]}}
        wf["188"] = {"class_type": "SamplerCustomAdvanced",
                     "inputs": {"noise": ["182", 0], "guider": ["183", 0],
                                "sampler": ["241", 1], "sigmas": ["241", 2],
                                "latent_image": ["167", 1]}}
    else:
        wf["184"] = {"class_type": "KSamplerSelect",
                     "inputs": {"sampler_name": "res_multistep"}}
        wf["185"] = {"class_type": "BasicScheduler",
                     "inputs": {"model": ["231", 0], "scheduler": "simple",
                                "steps": g.get("video_steps", 8), "denoise": 1}}
        wf["183"] = {"class_type": "BasicGuider",
                     "inputs": {"model": ["231", 0], "conditioning": ["167", 0]}}
        wf["188"] = {"class_type": "SamplerCustomAdvanced",
                     "inputs": {"noise": ["182", 0], "guider": ["183", 0],
                                "sampler": ["184", 0], "sigmas": ["185", 0],
                                "latent_image": ["167", 1]}}

    wf["189"] = {"class_type": "VAEDecode",
                 "inputs": {"samples": ["188", 0], "vae": ["234", 0]}}
    wf["190"] = {"class_type": "VAEDecodeAudio",
                 "inputs": {"samples": ["188", 0], "vae": ["235", 0]}}
    wf["237"] = {"class_type": "VHS_VideoCombine",
                 "inputs": {"images": ["189", 0], "audio": ["190", 0],
                            "frame_rate": 24, "loop_count": 0,
                            "filename_prefix": "视频/MiniMax-H3/AutoDL-8step",
                            "format": "video/h264-mp4", "pingpong": False,
                            "save_output": True}}
    return wf


OUTPUTS = {
    "RandomNoise": [("NOISE",)], "UNETLoader": [("MODEL",)],
    "LoraLoaderModelOnly": [("MODEL",)], "CLIPLoader": [("CLIP",)],
    "VAELoader": [("VAE",)],
    "MiniMaxH3MemoryEfficientSageAttentionPatch": [("MODEL",)],
    "MiniMaxH3MultiRateSamplerEXPT8": [("MODEL",), ("SAMPLER",), ("SIGMAS",)],
    "BasicGuider": [("GUIDER",)], "KSamplerSelect": [("SAMPLER",)],
    "BasicScheduler": [("SIGMAS",)],
    "SamplerCustomAdvanced": [("LATENT",), ("LATENT",)],
    "VAEDecode": [("IMAGE",)], "VAEDecodeAudio": [("AUDIO",)],
    "VHS_VideoCombine": [("VIDEO",)], "PrimitiveStringMultiline": [("STRING",)],
    "LoadImage": [("IMAGE",), ("MASK",)], "LoadAudio": [("AUDIO",)],
    "LoadVideo": [("VIDEO",), ("IMAGE",)],
    "MiniMaxH3ReferenceToVideo": [("CONDITIONING",), ("LATENT",)],
}

INPUT_SLOTS = {
    "LoraLoaderModelOnly": {"model": "MODEL"},
    "MiniMaxH3MemoryEfficientSageAttentionPatch": {"model": "MODEL"},
    "MiniMaxH3MultiRateSamplerEXPT8": {"model": "MODEL", "av_latent": "LATENT"},
    "BasicGuider": {"model": "MODEL", "conditioning": "CONDITIONING"},
    "BasicScheduler": {"model": "MODEL"},
    "SamplerCustomAdvanced": {"noise": "NOISE", "guider": "GUIDER",
                              "sampler": "SAMPLER", "sigmas": "SIGMAS",
                              "latent_image": "LATENT"},
    "VAEDecode": {"samples": "LATENT", "vae": "VAE"},
    "VAEDecodeAudio": {"samples": "LATENT", "vae": "VAE"},
    "VHS_VideoCombine": {"images": "IMAGE", "audio": "AUDIO"},
    "MiniMaxH3ReferenceToVideo": {"clip": "CLIP", "vae": "VAE", "audio_vae": "VAE",
                                  "prompt": "STRING"},
}

WIDGETS = {
    "RandomNoise": ["noise_seed"], "UNETLoader": ["unet_name", "weight_dtype"],
    "LoraLoaderModelOnly": ["lora_name", "strength_model"],
    "CLIPLoader": ["clip_name", "type", "device"], "VAELoader": ["vae_name"],
    "MiniMaxH3MemoryEfficientSageAttentionPatch": [],
    "MiniMaxH3MultiRateSamplerEXPT8": ["video_steps", "audio_steps",
                                        "shift_video", "shift_audio"],
    "BasicGuider": [], "KSamplerSelect": ["sampler_name"],
    "BasicScheduler": ["scheduler", "steps", "denoise"],
    "SamplerCustomAdvanced": [], "VAEDecode": [], "VAEDecodeAudio": [],
    "VHS_VideoCombine": ["frame_rate", "loop_count", "filename_prefix",
                         "format", "pingpong", "save_output"],
    "PrimitiveStringMultiline": ["value"],
    "LoadImage": ["image", "upload"], "LoadAudio": ["audio", "extra", "extra2"],
    "LoadVideo": ["video", "force_rate", "force_size", "custom_width",
                  "custom_height", "frame_load_cap", "skip_first_frames",
                  "select_every_nth", "single_image", "absolute_path"],
    "MiniMaxH3ReferenceToVideo": ["prompt_widget", "width", "height", "length",
                                  "ref_image_size"],
}

WIDGET_DEFAULTS = {
    "LoadImage": {"upload": "image"},
    "LoadAudio": {"extra": None, "extra2": None},
    "LoadVideo": {"force_rate": 0, "force_size": "Disabled",
                  "custom_width": 512, "custom_height": 512,
                  "frame_load_cap": 0, "skip_first_frames": 0,
                  "select_every_nth": 1, "single_image": 0,
                  "absolute_path": False},
}

POS = {
    "232": (40, 60), "231": (360, 60), "230": (680, 60), "241": (1000, 60),
    "233": (40, 260), "234": (360, 260), "235": (680, 260),
    "209": (40, 520), "167": (1000, 260), "182": (40, 800),
    "183": (360, 800), "184": (680, 800), "185": (1000, 800),
    "188": (1320, 800), "189": (1600, 800), "190": (1600, 920),
    "237": (1880, 800), "1000": (40, 1100), "1001": (340, 1100),
    "1002": (640, 1100), "1003": (940, 1100),
    "2000": (1240, 1100), "2001": (1540, 1100),
    "3000": (1840, 1100), "3001": (2140, 1100), "3002": (2440, 1100),
}


def to_ui(api):
    nodes, links, node_by_id = [], [], {}
    link_id = 1
    for nid, node in api.items():
        ct = node["class_type"]
        ins = node.get("inputs", {})
        outputs = [{"name": "output%d" % i, "type": t, "links": []}
                   for i, (t,) in enumerate(OUTPUTS[ct])]
        inputs, widget_vals = [], []
        widget_names = WIDGETS[ct]
        for key, val in ins.items():
            if isinstance(val, list) and len(val) == 2 and isinstance(val[0], (int, str)):
                inputs.append({"name": key,
                               "type": INPUT_SLOTS.get(ct, {}).get(key, "STRING"),
                               "link": None})
            elif key in widget_names:
                widget_vals.append(val)
        for wn in widget_names:
            if wn in WIDGET_DEFAULTS.get(ct, {}) and wn not in ins:
                widget_vals.append(WIDGET_DEFAULTS[ct][wn])
        if ct == "MiniMaxH3ReferenceToVideo":
            widget_vals = ["", ins.get("width", 1280), ins.get("height", 720),
                           ins.get("length", 243), ins.get("ref_image_size", "match")]
            if "prompt" not in ins:
                widget_vals[0] = SAMPLE_PROMPT
        nodes.append({
            "id": int(nid), "type": ct, "pos": POS.get(str(nid), (40, 1400)),
            "size": [380, 160], "flags": {}, "order": 0, "mode": 0,
            "inputs": inputs, "outputs": outputs, "widgets_values": widget_vals,
        })
        node_by_id[int(nid)] = nodes[-1]
    for nid, node in api.items():
        for key, val in node.get("inputs", {}).items():
            if isinstance(val, list) and len(val) == 2 and isinstance(val[0], (int, str)):
                src_id, src_slot = int(val[0]), int(val[1])
                dst_id, dst_slot = int(nid), None
                dst_node = node_by_id[dst_id]
                for i, inp in enumerate(dst_node["inputs"]):
                    if inp["name"] == key:
                        dst_slot = i
                        break
                src_type = OUTPUTS[node_by_id[src_id]["type"]][src_slot][0]
                links.append([link_id, src_id, src_slot, dst_id, dst_slot, src_type])
                dst_node["inputs"][dst_slot]["link"] = link_id
                node_by_id[src_id]["outputs"][src_slot]["links"].append(link_id)
                link_id += 1
    return {
        "last_node_id": max(node_by_id.keys()), "last_link_id": link_id - 1,
        "nodes": nodes, "links": links, "groups": [], "config": {},
        "extra": {}, "version": 0.4,
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model-prefix", default="MiniMax")
    ap.add_argument("--lora-prefix", default="")
    ap.add_argument("--out-dir", default=os.path.join(
        os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "workflows"))
    args = ap.parse_args()
    os.makedirs(args.out_dir, exist_ok=True)
    gen_std = {"sampler": "standard", "duration": 10, "width": 1280,
               "height": 720, "video_steps": 8}
    gen_exp = {"sampler": "expt8", "duration": 10, "width": 1280,
               "height": 720, "video_steps": 8, "audio_steps": 8,
               "lora_strength": 1.0}
    files = {
        "autodl_ref2va_multiref_8step_api.json": make_api(args.model_prefix, args.lora_prefix, gen_std),
        "autodl_ref2va_multiref_8step_standard.json": to_ui(make_api(args.model_prefix, args.lora_prefix, gen_std)),
        "autodl_ref2va_multiref_8step_expt8.json": to_ui(make_api(args.model_prefix, args.lora_prefix, gen_exp)),
    }
    for fn, data in files.items():
        with open(os.path.join(args.out_dir, fn), "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        print("WROTE", os.path.join(args.out_dir, fn))


if __name__ == "__main__":
    main()
