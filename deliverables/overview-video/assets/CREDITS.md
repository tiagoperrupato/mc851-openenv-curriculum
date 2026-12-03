# Asset credits

Every file in `assets/` is listed here. The "credit line" is the text used in the slide footnote (in Portuguese, since it appears on screen). Organization logos and blog images are used unmodified, with credit, for an academic presentation about the project. Files copied from the OpenEnv repository are BSD-3-Clause.

Downloaded/copied on 2026-09-15. Upstream commit for repo files: `da592956`.

## brand/

| File | Source | Credit line on slide | Used on | License / note |
|---|---|---|---|---|
| `openenv-avatar.webp` | https://cdn-avatars.huggingface.co/v1/production/uploads/6494d8058244c6997625ea36/MrPUfnPx0jb_G152WGESe.png (served as WebP, 200×200) | `Logo: huggingface.co/openenv` | 1 | OpenEnv organization avatar on the Hugging Face Hub; keep ≤160 px (low resolution) |
| `launch-thumbnail.png` | https://huggingface.co/blog/assets/openenv/thumbnail.png (1160×580) | `Imagem: blog Hugging Face, 23/10/2025` | 5 | Thumbnail of "Introducing OpenEnv" |
| `governance-banner.png` | https://huggingface.co/datasets/huggingface/documentation-images/resolve/main/openenv-expansion/banner.png (1300×650) | `Imagem: blog Hugging Face, 08/06/2026` | 11 (part 2) | Banner of "The Open Source Community is backing OpenEnv for Agentic RL", with committee logos |

## figures/

| File | Source | Credit line on slide | Used on | License / note |
|---|---|---|---|---|
| `ecosystem-diagram.png` | https://huggingface.co/datasets/huggingface/documentation-images/resolve/main/openenv-expansion/diagram.png (1814×960) | `Diagrama: blog Hugging Face, 08/06/2026` | 4 | "Any Trainer / Any Harness / Any Env → OpenEnv" |

## envs/

| File | Source | Credit line on slide | Used on | License / note |
|---|---|---|---|---|
| `unity-3dball.gif` | `OpenEnv/envs/unity_env/assets/unity_3dball.gif` (640×432, 190 frames) | `unity_env · repositório OpenEnv` | 3 | BSD-3 (repo) |
| `unity-pushblock.gif` | `OpenEnv/envs/unity_env/assets/unity_pushblock.gif` (640×432, 340 frames) | `unity_env · repositório OpenEnv` | 8 | BSD-3 (repo) |
| `dm-control-quadruped.png` | `OpenEnv/envs/dm_control_env/assets/quadruped.png` (1262×946) | `dm_control_env · repositório OpenEnv` | 8 | BSD-3 (repo) |
| `dm-control-cartpole.png` | `OpenEnv/envs/dm_control_env/assets/cartpole.png` (1262×946) | `dm_control_env · repositório OpenEnv` | 8 | BSD-3 (repo) |
| `openapps-demo.gif` | `OpenEnv/envs/openapp_env/assets/openapps-demo.gif` (400×229, 350 frames) | `openapp_env · repositório OpenEnv` | 8 | BSD-3 (repo) |

## screenshots/

Produced by `tools/capture_screenshots.py` (Playwright + local Chrome, logged-out profile, dark color scheme).

| File | Page | Credit line on slide | Used on |
|---|---|---|---|
| `echo-playground.png` | https://openenv-echo-env.hf.space/web/ after Reset and a `list_tools` Step | `Captura: Space openenv/echo_env, 15/09/2026` | 7 |
| `hub-org-header.png` | https://huggingface.co/openenv (header crop, member avatars excluded) | `Captura: huggingface.co/openenv, 15/09/2026` | 7 |
| `hub-org-card.png` | https://huggingface.co/openenv (organization card crop) | `Captura: huggingface.co/openenv, 15/09/2026` | not shown |

## Theme colors sampled from assets

- Ember accent `#ff4a11` and dark glow `#541e19` / `#2a1314`: brightest and background pixels of `openenv-avatar.webp`.
- Diagram pastels `#a8d0f8` (blue), `#c8c0f8` (violet), `#f8d8a8` (orange), `#c8f8e8` (mint), and inks `#5490e4`, `#e49c30`, `#54c060`: dominant colors of `ecosystem-diagram.png`.
