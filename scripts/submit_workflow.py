#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Submit a workflow JSON to a ComfyUI instance (AutoDL custom service).

Usage:
  python submit_workflow.py \
    --url https://<host>.seetacloud.com:<port> \
    --workflow workflows/autodl_ref2va_multiref_8step_api.json \
    [--prompt "text"] [--seed 12345] [--width 1280] [--height 720]

The workflow is wrapped as {"prompt": <dict>} exactly once.
"""
import argparse
import json
import sys
import urllib.request


def patch_workflow(workflow, prompt=None, seed=None, width=None, height=None):
    wf = json.loads(workflow)
    if prompt is not None:
        wf["209"]["inputs"]["value"] = prompt
    if seed is not None:
        wf["182"]["inputs"]["noise_seed"] = seed
    if width is not None:
        wf["167"]["inputs"]["width"] = width
    if height is not None:
        wf["167"]["inputs"]["height"] = height
    return wf


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--url", required=True, help="ComfyUI 根地址，如 https://host:port")
    ap.add_argument("--workflow", required=True, help="API 工作流 JSON 路径")
    ap.add_argument("--prompt")
    ap.add_argument("--seed", type=int)
    ap.add_argument("--width", type=int)
    ap.add_argument("--height", type=int)
    args = ap.parse_args()

    with open(args.workflow, encoding="utf-8") as f:
        wf = patch_workflow(f.read(), args.prompt, args.seed, args.width, args.height)

    body = json.dumps({"prompt": wf}).encode("utf-8")
    req = urllib.request.Request(
        args.url.rstrip("/") + "/prompt", data=body,
        headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            resp = json.load(r)
        print("submitted:", resp.get("prompt_id"))
    except Exception as e:
        print("ERROR:", e)
        sys.exit(1)


if __name__ == "__main__":
    main()
