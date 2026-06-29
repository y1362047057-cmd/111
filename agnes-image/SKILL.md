---
name: agnes-image
description: >
  Generate and edit images using the agnes-image-2.1-flash model via the Agnes API.
  Use when Codex needs to: (1) Generate images from text prompts,
  (2) Edit or transform existing images using image-to-image pipeline,
  (3) Batch-generate visual assets. Requires AGNES_API_KEY environment variable.
---

# Agnes Image Generation Skill

Generates or edits images using `agnes-image-2.1-flash` via the Agnes API at `https://apihub.agnes-ai.com`.

## Requirements

- `AGNES_API_KEY` environment variable must be set to your API key.
- Python packages: `openai` or `requests`.

## Usage

Use the bundled script `scripts/agnes_image_gen.py` for all image operations.

### Text-to-Image

```
python scripts/agnes_image_gen.py generate --prompt "A serene mountain landscape" --size "1024x1024" --output "output.png"
```

### Image-to-Image

```
python scripts/agnes_image_gen.py edit --prompt "Transform into cyberpunk" --image "input.jpg" --output "edited.png"
```

### Base64 Output

```
python scripts/agnes_image_gen.py generate --prompt "A cute cat" --size "1024x1024" --return-base64 --output "cat.png"
```

## API Details

- **Base URL**: `https://apihub.agnes-ai.com`
- **Endpoint**: `POST /v1/images/generations`
- **Model**: `agnes-image-2.1-flash`

### Parameters

| Parameter | Location | Description |
|---|---|---|
| `model` | top-level | Always `agnes-image-2.1-flash` |
| `prompt` | top-level | Text description (required) |
| `size` | top-level | Image size, e.g. `1024x1024` |
| `image` | top-level array | Image URLs or Data URI (for img2img) |
| `return_base64` | top-level | `true` for Base64 output (text-to-image) |
| `response_format` | `extra_body` | `"url"` or `"b64_json"` (img2img) |
| `n` | top-level | Number of images to generate |
