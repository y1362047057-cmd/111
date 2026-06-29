#!/usr/bin/env python3
"""
Agnes Image Generator CLI
Generates/edits images using agnes-image-2.1-flash via the Agnes API.
"""

import argparse
import base64
import os
import sys
import requests

API_BASE = "https://apihub.agnes-ai.com"
API_ENDPOINT = f"{API_BASE}/v1/images/generations"


def get_api_key():
    key = os.environ.get("AGNES_API_KEY")
    if not key:
        print("Error: AGNES_API_KEY environment variable not set.", file=sys.stderr)
        sys.exit(1)
    return key


def save_image(data: bytes, output_path: str):
    os.makedirs(os.path.dirname(output_path) or ".", exist_ok=True)
    with open(output_path, "wb") as f:
        f.write(data)
    print(f"Image saved to {output_path}")


def encode_image(image_path: str) -> str:
    with open(image_path, "rb") as f:
        return f"data:image/{os.path.splitext(image_path)[1].lstrip('.')};base64,{base64.b64encode(f.read()).decode()}"


def cmd_generate(args):
    """Text-to-image generation."""
    api_key = get_api_key()
    payload = {
        "model": "agnes-image-2.1-flash",
        "prompt": args.prompt,
        "size": args.size,
        "n": args.n,
    }

    if args.return_base64:
        payload["return_base64"] = True

    if args.response_format:
        payload.setdefault("extra_body", {})["response_format"] = args.response_format

    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }

    resp = requests.post(API_ENDPOINT, json=payload, headers=headers)
    resp.raise_for_status()

    data = resp.json()
    images = data.get("data", [])

    for i, img_data in enumerate(images):
        if args.return_base64 and "b64_json" in img_data:
            image_bytes = base64.b64decode(img_data["b64_json"])
        elif "url" in img_data:
            image_bytes = requests.get(img_data["url"]).content
        elif "b64_json" in img_data:
            image_bytes = base64.b64decode(img_data["b64_json"])
        else:
            print(f"Warning: No image data found for index {i}", file=sys.stderr)
            continue

        if len(images) == 1:
            out_path = args.output
        else:
            base_name, ext = os.path.splitext(args.output)
            out_path = f"{base_name}_{i}{ext}"

        save_image(image_bytes, out_path)

    print("Done.")


def cmd_edit(args):
    """Image-to-image generation."""
    api_key = get_api_key()
    payload = {
        "model": "agnes-image-2.1-flash",
        "prompt": args.prompt,
        "image": [],
        "n": args.n,
    }

    # Add input image(s)
    for img_path in args.image:
        payload["image"].append(encode_image(img_path))

    if args.response_format:
        payload.setdefault("extra_body", {})["response_format"] = args.response_format
    elif args.return_base64:
        payload.setdefault("extra_body", {})["response_format"] = "b64_json"

    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }

    resp = requests.post(API_ENDPOINT, json=payload, headers=headers)
    resp.raise_for_status()

    data = resp.json()
    images = data.get("data", [])

    for i, img_data in enumerate(images):
        if "url" in img_data:
            image_bytes = requests.get(img_data["url"]).content
        elif "b64_json" in img_data:
            image_bytes = base64.b64decode(img_data["b64_json"])
        else:
            print(f"Warning: No image data found for index {i}", file=sys.stderr)
            continue

        if len(images) == 1:
            out_path = args.output
        else:
            base_name, ext = os.path.splitext(args.output)
            out_path = f"{base_name}_{i}{ext}"

        save_image(image_bytes, out_path)

    print("Done.")


def main():
    parser = argparse.ArgumentParser(description="Agnes Image Generator")
    subparsers = parser.add_subparsers(dest="command", required=True)

    # Generate (text-to-image)
    gen_parser = subparsers.add_parser("generate", help="Text-to-image generation")
    gen_parser.add_argument("--prompt", required=True, help="Text prompt")
    gen_parser.add_argument("--size", default="1024x1024", help="Image size (e.g. 1024x1024)")
    gen_parser.add_argument("--output", required=True, help="Output file path")
    gen_parser.add_argument("--n", type=int, default=1, help="Number of images")
    gen_parser.add_argument("--return-base64", action="store_true", help="Return Base64 output")
    gen_parser.add_argument("--response-format", choices=["url", "b64_json"], help="Response format in extra_body")
    gen_parser.set_defaults(func=cmd_generate)

    # Edit (image-to-image)
    edit_parser = subparsers.add_parser("edit", help="Image-to-image generation")
    edit_parser.add_argument("--prompt", required=True, help="Text prompt")
    edit_parser.add_argument("--image", required=True, nargs="+", help="Input image path(s)")
    edit_parser.add_argument("--output", required=True, help="Output file path")
    edit_parser.add_argument("--n", type=int, default=1, help="Number of images")
    edit_parser.add_argument("--return-base64", action="store_true", help="Return Base64 output")
    edit_parser.add_argument("--response-format", choices=["url", "b64_json"], help="Response format in extra_body")
    edit_parser.set_defaults(func=cmd_edit)

    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
