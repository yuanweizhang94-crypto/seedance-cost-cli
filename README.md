# seedance-cost-cli — Seedance 2.6 ($0.02/s) & Meta Muse Video 2 (30s Native Audio) Cost CLI

[![Python >= 3.9](https://img.shields.io/badge/Python-%3E%3D3.9%20%7C%20Zero%20Deps-blue)](https://www.python.org)
[![Seedance 2.6](https://img.shields.io/badge/Seedance%202.6-%240.02%2Fs%20(Save%2085%25--91%25)-orange)](https://ai.gptyw.pro/video-api.html?utm_source=github&utm_medium=readme&utm_campaign=seedance-cost-cli)
[![Meta Muse Video 2](https://img.shields.io/badge/Meta%20Muse%20Video%202-30s%20Audio%20~%240.37-10b981)](https://studio.imzyw.com/?utm_source=github&utm_medium=readme&utm_campaign=seedance-cost-cli)
[![Z2U Escrow](https://img.shields.io/badge/Z2U%20Escrow-100%25%20Positive%20(%248.99%2B)-06b6d4)](https://www.z2u.com/shop/ywshop)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](./LICENSE)

> ### 🚀 Instant Web Studio, Global API Key & Escrow Store (2026-12-26 Live)
> - 🌍 **Global Web Studio (No +86 Phone · 40+ Models)**: <https://studio.imzyw.com/?utm_source=github&utm_medium=readme&utm_campaign=seedance-cost-cli>
> - 🔑 **Global API Key & Per-Second Benchmark ($15 USDT / $8.99 Z2U Escrow)**: <https://ai.gptyw.pro/video-api.html?utm_source=github&utm_medium=readme&utm_campaign=seedance-cost-cli>
> - 🛡️ **Z2U Buyer-Protected Escrow Store (`ywshop`, 100% Positive · 6 Visual Categories: Seedance 2.6 / PixVerse / Midjourney / Higgsfield / Leonardo / Runway)**: <https://www.z2u.com/shop/ywshop>
> - 🇨🇳 **中文视频工作台与实时算账总表（¥10 起充免月卡）**: <https://ai.gptyw.pro/video.html?utm_source=github&utm_medium=readme&utm_campaign=seedance-cost-cli>

Zero-dependency Python CLI for estimating and comparing AI video & image generation costs across **Seedance 2.6 from $0.02/s (all 5 modes — Save 85%–91% vs fal.ai / WaveSpeed / BytePlus)**, **Meta Muse Video 2 (720P 4–30s Native Synced Audio — ¥1.90 / ~$0.37 flat, Save 85%–89% vs $2.40 official)**, **HappyWan (Wan 4.0, up to 45s)**, **PixVerse V7 (up to 60s)**, **Kling 4.5 (up to 45s)**, **Banana 3 (`香蕉 3`)**, and **LJ image2.6 (`¥0.04/img`)** against official cloud benchmarks.

All arithmetic uses exact integer micro-yuan (`1,000,000 = ¥1.00 CNY = 1.00 YWave Credit`) with zero floating-point drift and zero third-party dependencies.

[English](#english) · [中文](#中文)

---

## English

### Quick Start

Run directly with Python 3.9+ (no install or dependencies required):

```bash
git clone https://github.com/yuanweizhang94-crypto/seedance-cost-cli.git
cd seedance-cost-cli
python3 -m seedance_cost_cli
```

Or install as a local CLI command (`seedance-cost`):

```bash
pip install .
seedance-cost compare -d 30 -r 720P
```

> **Ready to Render or Call the REST API (`https://studio.imzyw.com/api/open/v1`)?**
> - 🌍 **Global Web Studio (No +86 Phone)**: <https://studio.imzyw.com/?utm_source=github&utm_medium=readme&utm_campaign=seedance-cost-cli>
> - 🔑 **Global API Key ($15 USDT / $8.99 Z2U Escrow)**: <https://ai.gptyw.pro/video-api.html?utm_source=github&utm_medium=readme&utm_campaign=seedance-cost-cli>
> - 🛡️ **Z2U Escrow Store (`ywshop`, 100% Positive)**: <https://www.z2u.com/shop/ywshop>
> - 🇨🇳 **中文视频工作台（¥10 起充免月卡）**: <https://ai.gptyw.pro/video.html?utm_source=github&utm_medium=readme&utm_campaign=seedance-cost-cli>

### Commands

```bash
# Compare eligible video models for a 30s 720P clip (default — ranks Meta Muse Video 2 & Seedance 2.6)
python3 -m seedance_cost_cli compare -d 30 -r 720P

# Quote Meta Muse Video 2 (30s 720P + Native Synced Audio — flat ¥1.90 / ~$0.37 vs $2.40 official)
python3 -m seedance_cost_cli quote meta-muse-video-2 -d 30

# Compare Seedance 2.6 family routes only
python3 -m seedance_cost_cli compare -d 30 -r 720P -f seedance

# Compare 45s 720P clips vs Alibaba Cloud Bailian in JSON
python3 -m seedance_cost_cli compare -d 45 -r 720P --format json

# Compare 60s 1080P ultra-long shots as a Markdown table
python3 -m seedance_cost_cli compare -d 60 -r 1080P --format markdown

# Require reference-video support (automatically excludes no-ref per-run routes)
python3 -m seedance_cost_cli compare -d 30 -r 720P --ref-video

# Show exact per-second vs per-run breakeven durations
python3 -m seedance_cost_cli breakeven

# Print a duration cost matrix (10s to 60s)
python3 -m seedance_cost_cli matrix -r 720P

# List all verified video & image models with live model IDs
python3 -m seedance_cost_cli list
```

### Verified Public Retail Rates (2026-12-26, `1 Credit = ¥1.00 CNY ≈ $0.195 USD`)

| Model | Live Model ID | Billing / Spec | Credits / CNY | Approx. USD & Overseas Benchmark |
| :--- | :--- | :--- | :--- | :--- |
| **Seedance 2.6 Flash (Per-Second)** | `model-392400771926196214` | 4–30s, ref video same price | **720P `0.12/s` (¥0.12)** · **480P `0.10/s`** | **`$0.019–$0.023/s`** vs fal.ai `$0.16–$0.20/s` (**Save ~88%**) |
| **Seedance 2.6 Flash (Per-Run)** | `model-392334768842175204` | 4–30s, no ref (`>=25s` 720P / `>=19s` 480P) | **720P `3.00/run` (¥3.00)** · **480P `1.90/run`** | **`~$0.58 / 30s clip`** vs Volcengine ~¥45.30 |
| **Seedance 2.6 Full Saver (Per-Run)** | `model-1797839494588339` | 5–30s (30 ref imgs + 10 ref vids + 10 ref audios, `>=16s` breakeven) | **720P `5.00/run` (¥5.00)** | **`~$0.032/s` @ 30s (`~$0.98/clip`)** vs BytePlus/WaveSpeed `$0.25–$0.50/s` (**Save 87%–91%**) |
| **Seedance 2.6 Flagship (Per-Second)** | `model-392314331259042377` | 10–30s (`ACTIVE`, 30 ref imgs + 10 ref vids + 10 ref audios) | **720P `0.33/s` (¥0.33)** | **`~$0.064/s`** (best for 10–15s Flagship clips) |
| **Seedance 2.6 Standard (Per-Run)** | `model-392326527665961837` | 10–30s (no ref video) | **720P `8.20/run` (¥8.20)** | Standard backup queue |
| **Meta Muse Video 2 (Native Audio)** | `model-394873088030400010` | 720P 4–30s + synced Foley/audio + 10 ref imgs | **`1.90/run` flat (¥1.90)** | **`~$0.37 / 30s clip` (`$0.012/s`)** vs `$2.40` Official (**Save 85%–89%**) |
| **HappyWan Special (Per-Second)** | `model-388373234946412546` | 10–45s continuous single shot | **480P `0.12/s` · 720P `0.18/s` · 1080P `0.30/s`** | **`$0.023–$0.058/s`** vs Runway `$0.12/s` (**Save ~70%**) & Bailian (**Save 60%–75%**) |
| **HappyWan Per-Run (no-ref)** | `model-391156574416556714` | 5–45s (`>=34s` 480P / `>=42s` 720P) | **480P `4.025/run` · 720P `7.475/run`** | Flat-rate long-shot saver |
| **PixVerse V7 Special** | `model-1797423901545409` | 10–60s ultra-long shot | **480P `0.115/s` · 720P `0.207/s` · 1080P `0.345/s`** | **`$0.067/s` 1080P** (~62% below ~¥0.90/s official) |
| **Kling 4.5** | `model-390902319505469232` | 10–45s (480P draft → 1080P final) | **480P `0.184/s` · 1080P `0.6325/s`** | First/last frame workflow |
| **Banana 3 (`香蕉 3`)** | `model-1796815661017002` | Single image (up to 9 ref imgs) | **1K `0.345` · 2K `0.46` · 4K `0.69`** | `$0.067–$0.13/img` |
| **LJ image2.6** | `model-1793885493943591` | Single keyframe image | **1K `0.04` · 2K `0.06` · 4K `0.10`** | `$0.008–$0.02/img` |

- **Global Gateway**: `https://studio.imzyw.com/api/open/v1` (No +86 phone, $15 USDT or $8.99+ Z2U Escrow)
- **China Direct**: `https://yw.ljvideo.cn` (`/api/open/v1`, `/api/compat/v1`, `/api/compat/v3` — ¥10 min WeChat/Alipay)

### Tests & PyPI Packaging

```bash
python3 -m unittest discover -s tests -v
```

---

## 中文

零依赖 Python 命令行成本估算工具，实时对比 **Seedance 2.6（全 5 档：Flash ¥0.10–¥0.12/s、经济版超级特惠 ¥5.00/30s）**、**Meta Muse Video 2（720P 4–30s 原生同步音轨一口价 ¥1.90/次）**、**HappyWan（万相 4.0，最长 45s）**、**PixVerse V7（最长 60s）**、**Kling 4.5（最长 45s）**、**Banana 3（香蕉 3）**、**LJ image2.6（¥0.04/张）** 的公开零售价与 **fal.ai / BytePlus / 火山引擎 / 阿里云百炼** 官方参考价。内部全程采用精确整数微元（`1,000,000 = ¥1.00`）计算，无浮点误差、无第三方依赖。

- 🌍 英文免 +86 手机号工作台与 REST 网关：[studio.imzyw.com](https://studio.imzyw.com/?utm_source=github&utm_medium=readme&utm_campaign=seedance-cost-cli)
- 🇨🇳 中文视频工作台与实时算账总表：[ai.gptyw.pro/video.html](https://ai.gptyw.pro/video.html?utm_source=github&utm_medium=readme&utm_campaign=seedance-cost-cli)
- 网页交互计算器：[seedance-2-5-cost-calculator](https://yuanweizhang94-crypto.github.io/seedance-2-5-cost-calculator/)
- 多协议 API 模板：[ywave-seedance-api-starter](https://github.com/yuanweizhang94-crypto/ywave-seedance-api-starter)

## License

[MIT](LICENSE)
