<div align="center">

# ClashLab · Clash of Clans tactical overlay

**Out-of-process · zero injection · screen only** — recon screenshot → calibration → recognition & scoring → tactical marks → 2D simulation, one reproducible pipeline.

[![License: MIT](https://img.shields.io/badge/license-MIT-3da639.svg)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.13-3776ab.svg)](requirements.txt)
[![Platform](https://img.shields.io/badge/platform-Windows%2010%2F11-0078d4.svg)]()
[![Tests](https://img.shields.io/badge/tests-python%20unittest-brightgreen.svg)]()

[中文](README.md) · [English](README.en.md)

</div>

> **Unofficial tool**: not affiliated with Supercell. Overlay tools may violate the game ToS in some contexts; emulator use is a grey area — assess the risk yourself, never use in official events.
>
> **100% open source**: code, data and docs in this repo, MIT, no telemetry, no server, no account, no game injection.

![PANEL](docs/screenshots/panel.png)

## Status (2026-11-29)

| Deliverable | State |
|---|---|
| Desktop annotator **v4.9** | 225-image library · 25 labels · 38 classes · type highlight check · TH15/16 selector |
| Recognition model | `models/versions/v49_25labels` (gate 1,262,664 B / emb 1,360,463 B / 38 classes) |
| Training data | `dataset/labels` 25 files (TH15 x5 + TH16 x20, 2,280 building instances) |
| Export dir | desktop app writes to `E:\ClashLab\exports` (off the C: drive) |
| EXE | built on demand (local v4.8 packaged, v4.9 pending) |

## Update (2026-11-29)

- **Annotator v4.9**: TH15/TH16 selector; pre-annotation respects per-TH building caps
- **Count caps**: keep only the top-N most confident per class → 6-image precision **0.707 → 0.764**, extra predictions 165 → 115
- **Retrain on 25 labels**: TH16 recall **0.684 → 0.718**; TH15 recall 0.302 → 0.430 on 5 new TH15 bases
- **Official Chinese type names** from ClashKing translations (小博木屋 / 烟花炮手塔 / 守卫神殿 / 反击之塔 / 酸腐圣水坩埚 / 精制台 …)
- **Per-type highlight**: pick a class → its buildings glow green, others dim, for fast review
- **Storage cleanup**: labels/models/exports all on E:, project residue on C: cleared

## Model snapshot (leaky split — evaluation images are in the training set)

| Split | Precision | Recall | Type |
|---|---|---|---|
| TH16 (6 images) | 0.768 | 0.718 | 0.988 |
| TH15 (5 images) | 0.698 | 0.430 | 0.988 |

Caps: `models/hybrid_caps.json` (TH15 x35 classes / TH16 x38 classes), derived robustly from annotations.

## Features

| Capability | Description |
|---|---|
| HUD / PANEL | on-screen marks (click-through) or a side panel |
| Calibration | 44x44 DLT homography, auto re-calibration |
| Layout scoring | 7 weighted metrics -> 0-100 + S/A/B/C/D/F with weak-point directions |
| Weak points -> tactics | TH bias / air / ground coverage feed the brief |
| Giant-arrow diagram | deployment ring + arrow paths + numbered air defenses (PNG) |
| 2D simulation | candidate drop points with estimated destruction |
| Pre-battle brief | rule engine, optional LLM review |
| Base annotator | 225-image library · corner calibration · auto pre-annotation · type highlight · JSON export |

## Quick start

```powershell
git clone https://github.com/Z1wind/clashlab-overlay.git
cd clashlab-overlay
python -m pip install -r requirements.txt

python run_overlay.py --show --mode HUD --always-on-top --run-seconds 8
python -m unittest discover -s tests
```

Annotator: run the EXE (portable) or `python tools/desktop_app.py`.

## Roadmap (open)

- [ ] Continuous wall-line extraction (template matching)
- [ ] Automatic screen detection (needs a detector, not a classifier)
- [ ] HUD avoidance during attack view (field test)
- [ ] Cap tables for TH13/14/17/18 (needs labels at those levels)
- [ ] Honest held-out evaluation (bases never seen in training)

## Known limitations

- Recognition is evaluated **leaky** (training images); TH15 recall is only 0.430 and needs more labels;
- Wall lines: extraction rejected, two scoring metrics stay N/A;
- Vision LLMs: fine for OCR, not for building classification;
- Platform: Windows + LDPlayer 1280x720 only.

## Privacy

- No injection, no game memory, no game-server calls;
- No keys in the repo; LLM channel comes from local config/env;
- `out/`, `dist/`, `dataset/` are runtime/training artifacts.

## License & credits

- MIT (see [LICENSE](LICENSE));
- Scoring metrics ported from [clash-blueprint-engine](https://github.com/koniz-dev/clash-blueprint-engine) (MIT);
- Cross-validation reference: [clash-of-clans-base-validator](https://github.com/Peter537/clash-of-clans-base-validator) (MIT);
- Building assets / official Chinese strings: [ClashKingAssets](https://github.com/ClashKingInc/ClashKingAssets);
- History: [docs/WORKLOG.md](docs/WORKLOG.md) · [CHANGELOG.md](CHANGELOG.md).
