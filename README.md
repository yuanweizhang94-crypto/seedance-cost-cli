# seedance-cost-cli — Live AI Video API Cost CLI (Seedance 2.6 · HappyWan · PixVerse V7 · Kling 4.5)

[![Python >= 3.9](https://img.shields.io/badge/Python-%3E%3D3.9%20%7C%20Zero%20Deps-blue)](https://www.python.org)
[![Web Studio](https://img.shields.io/badge/Web%20Studio-studio.imzyw.com-10b981)](https://studio.imzyw.com/?utm_source=github&utm_medium=readme&utm_campaign=seedance-cost-cli)
[![Seedance 2.6](https://img.shields.io/badge/Seedance%202.6-%240.037--%240.044%2Fs%20(Save%2075%25--80%25)-orange)](https://ai.gptyw.pro/video-api.html?utm_source=github&utm_medium=readme&utm_campaign=seedance-cost-cli)
[![Telegram Bot](https://img.shields.io/badge/Telegram-%40YWaveStudioBot%20(%2B5%25%20USDT)-26A5E4)](https://t.me/YWaveStudioBot)
[![Z2U Escrow](https://img.shields.io/badge/Z2U%20Escrow-ywshop%20(%248.99%2B)-06b6d4)](https://www.z2u.com/shop/ywshop)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](./LICENSE)

Zero-dependency Python CLI synced **2026-12-28** directly with live **`https://studio.imzyw.com/api/public/models`** credit pricing (with built-in 12h success rate, avg render time, and stability tags). Compare **Seedance 2.6 Flash ($0.037–$0.044/s, save 75%–80% vs Western APIs)**, **Seedance 2.6 Pro Saver**, **HappyWan (Promo & Per-Sec, 2–45s)**, **PixVerse V7 (10–60s)**, **Kling 4.5 (4–45s)**, **YW Image 2.6 Fast**, and **Nano Banana 3** using exact integer micro-credits (`1,000,000 = 1.00 Credit`).

> ### 🚀 Global Web Studio, Unified API & Instant Key Delivery (EN/RU)
> - 🌍 **Web Studio (No +86 Phone · EN/RU)**: <https://studio.imzyw.com/?utm_source=github&utm_medium=readme&utm_campaign=seedance-cost-cli>
> - ⚡ **Unified REST API Base**: `https://studio.imzyw.com/api/open/v1` · **Live 12h Health API**: `https://studio.imzyw.com/api/public/models`
> - 🤖 **24/7 USDT Key Delivery (`+5% Bonus Credits`)**: <https://t.me/YWaveStudioBot>
> - 🔑 **API Pricing & Benchmark Guide**: <https://ai.gptyw.pro/video-api.html?utm_source=github&utm_medium=readme&utm_campaign=seedance-cost-cli>
> - 📚 **English Tutorials**: <https://gpt.imzyw.com/?utm_source=github&utm_medium=readme&utm_campaign=seedance-cost-cli>
> - 🛡️ **Z2U Buyer-Protected Escrow (`$8.99+`)**: <https://www.z2u.com/shop/ywshop>

---

## Prepaid Credit Packs (Never Expire · Auto-Refund on Failed Jobs)

| Pack | Price (USD) | Credits | Effective Rate |
| :--- | ---: | ---: | ---: |
| **Starter Pack** | `$15` | `75 Credits` | `$0.200/cr` |
| **Creator Pack** | `$39` | `200 Credits` | `$0.195/cr` |
| **Studio Volume Pack** | `$89` | `480 Credits` | `$0.185/cr` *(default)* |

**Payments**: Credit/Debit Card & Apple Pay (Checkout on `studio.imzyw.com`), **On-Chain USDT (`+5% Bonus Credits`, Web & `@YWaveStudioBot` 24/7 instant key delivery)**, and **Z2U Escrow (`$8.99+`)**.

---

## Quick Start

```bash
git clone https://github.com/yuanweizhang94-crypto/seedance-cost-cli.git
cd seedance-cost-cli
python3 -m seedance_cost_cli
```

Or install locally:

```bash
pip install .
seedance-cost compare -d 30 -r 720P --pack studio
```

## Commands

```bash
# Compare all eligible video models for a 30s 720P clip
python3 -m seedance_cost_cli compare -d 30 -r 720P

# Compare Seedance 2.6 family routes only at Starter Pack rate
python3 -m seedance_cost_cli compare -d 30 -r 720P -f seedance --pack starter

# Quote HappyWan Promo (Flat) 45s 720P in JSON
python3 -m seedance_cost_cli quote happywan-promo-flat -d 45 --format json

# Compare 60s 1080P clips as Markdown
python3 -m seedance_cost_cli compare -d 60 -r 1080P --format markdown

# Require reference-video support (excludes flat no-ref routes)
python3 -m seedance_cost_cli compare -d 30 -r 720P --ref-video

# Show exact per-second vs flat-rate breakeven durations
python3 -m seedance_cost_cli breakeven

# Print a duration cost matrix (10s to 60s)
python3 -m seedance_cost_cli matrix -r 720P

# List all verified video & image models with live model IDs & stability tags
python3 -m seedance_cost_cli list
```

## Live Model Catalog (2026-12-28 · Studio Pack `$0.1854/cr`)

| Model | Model ID | Spec | Live Credit Price | Approx. USD | Stability Tag |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Seedance 2.6 Flash (Per-Sec)** | `model-392400771926196214` | 4–30s, ref video same rate | **480P `0.20/s` · 720P `0.24/s`** | **`$0.037–$0.044/s`** *(75%–80% off)* | `Fastest & Stable` |
| **Seedance 2.6 Flash (Flat Rate)** | `model-392334768842175204` | 4–30s, no ref video | **480P `3.80` · 720P `6.00`** | **`~$0.70 / ~$1.11`** *(>=20s / >=26s)* | `Fastest & Stable` |
| **Seedance 2.6 Pro (Per-Sec)** | `model-392314331259042377` | 10–30s (30 img + 10 vid + 10 aud) | **720P `0.66/s`** | **`~$0.122/s`** | `Fastest & Stable` |
| **Seedance 2.6 Pro Saver (Flat)** | `model-1797839494588339` | 5–30s (30 img + 10 vid + 10 aud) | **720P `10.00/clip`** | **`~$1.85/clip`** *(>=16s vs Pro Per-Sec)* | `Stable · Longer queue` |
| **HappyWan Promo (Flat)** | `model-395663641099104262` | 2–45s, no ref video | **480P `2.30` · 720P `4.60`** | **`~$0.43 / ~$0.85`** | `Flash pool · May pause` |
| **HappyWan (Per-Sec)** | `model-388373234946412546` | 10–45s (50 img + 10 vid + 10 aud) | **480P `0.216/s` · 720P `0.324/s` · 1080P `0.54/s`** | **`$0.040–$0.100/s`** | `Stable` |
| **HappyWan Flat (Image/Text)** | `model-391156574416556714` | 5–45s, no ref video | **480P `8.05` · 720P `14.95`** | **`~$1.49 / ~$2.77`** *(480P >=38s)* | `Stable · Longer queue` |
| **Kling 4.5 (Per-Sec)** | `model-390902319505469232` | 4–45s, first/last frame | **480P `0.232/s` · 1080P `0.6815/s`** | **`$0.043 / $0.126/s`** | `Busy · May retry` |
| **PixVerse V7** | `model-1797423901545409` | 10–60s single shot | **480P `0.1553/s` · 720P `0.2795/s` · 1080P `0.4658/s`** | **`$0.029–$0.086/s`** | `Fastest & Stable` |
| **YW Image 2.6 Fast** | `model-102055135080873991` | Keyframe image | **1K `0.04` · 2K `0.06` · 4K `0.10`** | **`$0.007–$0.019/img`** | `Fastest & Stable` |
| **Nano Banana 3** | `model-1796815661017002` | High-fidelity image | **1K `0.345` · 2K `0.46` · 4K `0.69`** | **`$0.064–$0.128/img`** | `Fastest & Stable` |

## Tests

```bash
python3 -m unittest discover -s tests -v
```

## Related Tools

- [Interactive Web Cost Calculator](https://yuanweizhang94-crypto.github.io/seedance-2-5-cost-calculator/)
- [API Starter Kit (`ywave-seedance-api-starter`)](https://github.com/yuanweizhang94-crypto/ywave-seedance-api-starter)
- [MCP Server for Cursor & Claude (`ywave-ai-video-mcp`)](https://github.com/yuanweizhang94-crypto/ywave-ai-video-mcp)

## License

[MIT](LICENSE)
