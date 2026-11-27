# Cyberdelia Camera Prompt Presets — ComfyUI

<p align="center">
  <img src="https://raw.githubusercontent.com/cyberdeliaAI/comfyui-cyberdelia-metadata/main/assets/icon.png" alt="Cyberdelia AI Lab" width="200">
</p>

[![Tests](https://github.com/cyberdeliaAI/ComfyUI-Camera-Prompt-Presets/actions/workflows/tests.yml/badge.svg)](https://github.com/cyberdeliaAI/ComfyUI-Camera-Prompt-Presets/actions/workflows/tests.yml)
[![License: GPL-3.0](https://img.shields.io/badge/License-GPL--3.0-blue.svg)](LICENSE)

By **Cyberdelia AI Lab** · [Comfy Registry publisher](https://registry.comfy.org/publishers/cyberdelia)

Choose a **JSON library** and a **named photography preset** from a dropdown. The node appends the selected camera suffix, or leaves the base prompt unchanged when **None (no camera prompt)** is selected.

## Installation

1. Open a terminal in your ComfyUI `custom_nodes` directory.
2. Clone the repository:

   ```bash
   git clone https://github.com/cyberdeliaAI/ComfyUI-Camera-Prompt-Presets.git
   ```

   Or download ZIP via GitHub **Code → Download ZIP** and extract the folder into `ComfyUI/custom_nodes/`.
3. Restart ComfyUI and refresh the browser (hard refresh if needed).
4. Add node **prompt → camera → Camera Prompt Presets (JSON)**.
5. Connect `final_prompt` to the positive text encoder of your Krea 2 workflow.

No pip packages are required beyond the normal ComfyUI installation.

## How to use

- `base_prompt`: type a scene prompt or convert this widget to an input and connect another STRING node.
- `library`: choose from the bundled JSON libraries or your own uploaded JSON files. New nodes default to `default.json`.
- `preset`: dynamically shows **None (no camera prompt)** plus the titles in the selected JSON. Choose **None** to leave the base prompt unchanged (no camera suffix).
- `Upload JSON...`: pick a JSON file from your computer. It is checked and stored on the ComfyUI server in `ComfyUI/input/camera_prompt_presets/`. After upload, the new file is selected automatically.
- `Refresh libraries`: refresh the library list and choices after editing a JSON on disk.

Outputs:

1. `final_prompt` — base prompt + two newlines + camera suffix
2. `camera_suffix` — selected camera prompt only
3. `preset_title` — selected title, or `None (no camera prompt)` when disabled

When you queue the workflow, the server reads the selected JSON file again. Edited libraries are automatically detected as changed by ComfyUI caching. **The dropdown refreshes when you switch libraries, upload, or press Refresh libraries.**

## JSON format

```json
{
  "name": "My Camera Presets",
  "version": "1.0",
  "description": "Camera looks for everyday scenes.",
  "presets": [
    {
      "title": "Early phone - Medium",
      "category": "Mobile Phone",
      "prompt": "An authentic amateur snapshot from a cheap 2005 mobile phone..."
    },
    {
      "title": "Indoor harsh flash",
      "category": "Flash",
      "prompt": "A casual early-2000s snapshot with flat direct flash..."
    }
  ]
}
```

Each preset requires `title` and `prompt`. The library metadata (`name`, `version`, `description`) and preset `category` are optional. The preset dropdown uses titles, which must be unique within each library. The node supplies the reserved title `None (no camera prompt)` automatically. The default library is **`built_in:default.json`** and its first preset is **Mobile Phone | Medium (2005)**.

The bundled `default.json` provides **16 curated everyday camera presets** across mobile phones, digital compacts, webcams, film and camcorders. The bundled `early_mobile_phone.json` library includes **24 full prompts** and **10 compact prompts** from the Krea 2 mobile-phone prompt collection. The included `other_camera_looks.json` contains **14 more camera styles**, such as cheap digital compacts, webcams, VHS, disposable film, instant film and early smartphone cameras.

## Included JSON libraries

| Library | Presets | Use |
|---|---:|---|
| `default.json` | 16 | Curated popular choices (duplicates of full libraries) |
| `early_mobile_phone.json` | 34 | Early-2000s cheap mobile cameras |
| `other_camera_looks.json` | 14 | Digital compacts, webcams, VHS, instant photos |
| `analog_film.json` | 8 | Color/B&W negative, slide and film processing |
| `historical_processes.json` | 7 | Daguerreotypes through 1960s family prints |
| `lens_effects.json` | 8 | Fisheye, macro, tilt-shift and unusual optics |
| `professional_photography.json` | 8 | Studio, editorial, street, architecture, sports |
| `sdxl_tag_suffixes.json` | 6 | SDXL tag-style suffixes; **not Krea 2 optimized** |
| [`glamour_photography.json`](libraries/glamour_photography.json) | 8 | Understated polish, evening glamour, movement, event flash |
| [`beauty_photography.json`](libraries/beauty_photography.json) | 8 | Skin texture, makeup finishes, color fidelity, hair |
| [`fashion_editorial.json`](libraries/fashion_editorial.json) | 8 | Runway, lookbook, street style, garment construction |
| [`natural_portraits.json`](libraries/natural_portraits.json) | 8 | Available light, candid expressions, group and environmental portraits |
| [`lifestyle_photography.json`](libraries/lifestyle_photography.json) | 8 | Everyday scenes at home, work, cafes, and on the move |
| [`modern_camera_looks.json`](libraries/modern_camera_looks.json) | 8 | Current phone modes, compact cameras, mirrorless raw, DSLR JPEG |
| [`studio_lighting.json`](libraries/studio_lighting.json) | 8 | Clamshell, butterfly, Rembrandt, and other studio light patterns |
| [`social_media_photography.json`](libraries/social_media_photography.json) | 8 | Selfies, creator portraits, casual snapshots, and feed framing |

The 16 libraries contain **165 entries and 149 unique prompts**. The 16 curated entries in `default.json` repeat suffixes from other bundled libraries.

The eight contemporary libraries use plain English sentences written as suffixes for Krea 2. Put the subject, action and setting in `base_prompt`, then choose one suffix for the look you want. Use **Understated Glamour Finish** or **Lightly Edited Digital Portrait** for a subtle finish. Use **Butterfly Beauty Dish** for a specific light pattern or **Main-Camera Smartphone Daylight** for a modern phone-camera look. Some choices specify framing or lighting, so pair them with a scene prompt that leaves those details open.

## Example JSON files and scenes

The `examples/` folder provides ready-to-copy templates and sample base prompts:

- [`examples/minimal.json`](examples/minimal.json) — smallest practical JSON format, 3 presets
- [`examples/custom_camera_presets.json`](examples/custom_camera_presets.json) — expanded format with categories and 5 presets
- [`examples/BASE_PROMPTS.md`](examples/BASE_PROMPTS.md) — six example base prompts and suggested camera presets

Upload an example using **Upload JSON...**, or copy it into `libraries/` and press **Refresh libraries**. The shipped `libraries/default.json` is recognized automatically and is the initial dropdown library. Changing the default JSON file on disk does not require editing the Python node.

## Notes

- Uploaded files remain in `ComfyUI/input/camera_prompt_presets/` and may be edited in any text editor. Re-uploading a filename replaces that uploaded file.
- The `library` selection is saved as a reference in the workflow. If you move the workflow to another ComfyUI computer, also copy the JSON file. If a saved library or preset is missing, the node **retains the original selection, displays a warning in its title, and fails validation when queued** instead of silently substituting a different camera effect. Selecting **None** always outputs only the base prompt, even when the library is unavailable.
- Changing the JSON files does **not** require restarting ComfyUI; press `Refresh libraries` to update the dropdown list.
- Intended for **self-hosted ComfyUI** installations with access to custom nodes and their server extensions; this has not been validated on ComfyUI Cloud or other restricted hosts.
- This is a new implementation and has passed local Python and JavaScript checks, but has **not yet been tested in a running ComfyUI editor**.

## Troubleshooting

- **Dropdown does not update**: hard refresh the ComfyUI browser, then click `Refresh libraries`.
- **Workflow reports invalid preset**: the title was renamed or removed from JSON. The node preserves the original title and shows a warning; restore the JSON or explicitly choose another preset. Use **None** if you do not want a camera effect.
- **Uploaded file missing after moving computers**: copy the corresponding `.json` from `input/camera_prompt_presets/`.
- **Syntax error**: JSON requires double-quoted keys/values and no trailing commas.

## Cyberdelia publishing setup

This repository uses the same [GPL-3.0](LICENSE) license and Cyberdelia astronaut artwork as [Cyberdelia Image Metadata](https://github.com/cyberdeliaAI/comfyui-cyberdelia-metadata). The [Tests workflow](.github/workflows/tests.yml) runs Python and frontend checks and supplies the badge above.

The [`pyproject.toml`](pyproject.toml) file targets the [`cyberdelia` Registry publisher](https://registry.comfy.org/publishers/cyberdelia). The [Publish workflow](.github/workflows/publish.yml) runs on pushes to `main` that change `pyproject.toml` and can also be dispatched manually. It uses the GitHub Actions secret `REGISTRY_ACCESS_TOKEN`. GitHub library updates are available from the repository, and Registry installs receive them with a newly published package version.

The icon currently links to the shared Cyberdelia artwork in the public Image Metadata repository. A unique icon can replace it later.

## Local checks

Run `python -m unittest discover -s tests -v` in this folder to check the bundled JSON, library discovery, preset uniqueness in the contemporary libraries, and prompt composition. Run `node --check web/camera_prompts.js` to check frontend syntax. You can test the dropdown in your running ComfyUI editor.
