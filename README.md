# seedance-cost-cli — Live 2027 AI Video API Cost CLI (Seedance 2.6 · MAGI 2.5 · HappyWan · PixVerse V7 · Kling 4.5)

[![Python >= 3.9](https://img.shields.io/badge/Python-%3E%3D3.9%20%7C%20Zero%20Deps-blue)](https://www.python.org)
[![Free Web Calculator](https://img.shields.io/badge/Free%20Web%20Calculator-studio.imzyw.com%2Ftools-059669)](https://studio.imzyw.com/tools/seedance-cost-calculator?utm_source=github&utm_medium=readme&utm_campaign=seedance-cost-cli)
[![Web Studio](https://img.shields.io/badge/Web%20Studio-studio.imzyw.com-10b981)](https://studio.imzyw.com/?utm_source=github&utm_medium=readme&utm_campaign=seedance-cost-cli)
[![2027 Benchmark](https://img.shields.io/badge/2027%20Benchmark-Save%2076%25--80%25%20vs%20Relays-orange)](https://gpt.imzyw.com/guides/seedance-2-6-api-pricing-2027-genmagic-poyo-fal-ai-vs-ywave.html?utm_source=github&utm_medium=readme&utm_campaign=seedance-cost-cli)
[![Hosted MCP](https://img.shields.io/badge/Hosted%20MCP-16%20Tools-7c3aed)](https://studio.imzyw.com/api/mcp)
[![Telegram Bot](https://img.shields.io/badge/Telegram-%40YWaveStudioBot%20(%2B5%25%20USDT)-26A5E4)](https://t.me/YWaveStudioBot)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](./LICENSE)

Zero-dependency Python CLI synced **2027-01-01** directly with live **`https://studio.imzyw.com/api/public/models`** credit pricing. Compare **Seedance 2.6 Pro 30s Flat (`$1.48 USDT` / `$1.75 Card`)**, **Seedance 2.6 Flash**, **MAGI 2.5 Promo 1080P (`$1.24 USDT`)**, **HappyWan 45s Flat (`$1.38–$2.23 USDT`)**, **Seedance 2.0 Fast 15s (`$0.39 USDT`)**, **PixVerse V7 (10–60s)**, and **Kling 4.5 (4–45s)** against metered relays (**GenMagic `$0.246/s` · PoYo `$0.253/s` · WaveSpeedAI `~$0.342/s` · fal.ai `~$0.505/s`**) using exact integer micro-credits (`1,000,000 = 1.00 Credit`).

> ### 🚀 Global Web Studio, 2027 Benchmark & Hosted 16-Tool MCP
> - 📊 **2027 5-Provider API Pricing Benchmark**: <https://gpt.imzyw.com/guides/seedance-2-6-api-pricing-2027-genmagic-poyo-fal-ai-vs-ywave.html>
> - 🌍 **Web Studio (1-Click Google/GitHub Sign-In · EN/RU · 10-Chain USDT/USDC from $2 +5% & Card from $5)**: <https://studio.imzyw.com/?utm_source=github&utm_medium=readme&utm_campaign=seedance-cost-cli>
> - 🧮 **Interactive Web Cost Calculator (Zero Install · Same-Model vs fal.ai / GenMagic / PoYo / WaveSpeed)**: <https://studio.imzyw.com/tools/seedance-cost-calculator>
> - 🛠️ **Free Browser AI Video Tools (Prompt Studio · TikTok/Shorts Safe-Zone · SRT Storyboard)**: <https://studio.imzyw.com/tools>
> - 📋 **2027 Audited Global Pricing Benchmark (Native on studio.imzyw.com)**: <https://studio.imzyw.com/compare/seedance-2-6-pricing>
> - 📌 **Dedicated Single-Model Flat Pricing Pages**: [Seedance 2.6 30s Flat ($1.48–$1.75)](https://studio.imzyw.com/models/seedance-2-6-30s-flat-rate) · [HappyWan 45s Flat ($1.38–$2.23)](https://studio.imzyw.com/models/happywan-45s-flat-rate) · [Kling 4.5 PAYG](https://studio.imzyw.com/models/kling-4-5-pay-as-you-go) · [MAGI 2.5 1080P ($1.24)](https://studio.imzyw.com/models/magi-2-5-1080p-flat-rate)
> - 🇨🇳 **China Domestic Portal (CN · `1 积分 = ¥1.00` · ¥10起充 · 一口价与剪映草稿)**: <https://video.imzyw.com/> · [国内全网比价与 1 积分 = ¥1.00 换算总表 (`/yw-models`)](https://video.imzyw.com/yw-models) · [YWave 国内实时模型广场 (`yw.ljvideo.cn/models`)](https://yw.ljvideo.cn/models)（2027-01-02 实时价：Seedance 2.6 30s `¥4.20` · 2.6 Flash `¥1.90/¥2.80` · HappyWan 45s `¥3.90/¥5.10/¥6.30` · Seedance 2.5 30s `¥3.00/¥4.10` · MAGI 2.5 1080P `¥3.50` · 可灵 4.5 `¥0.16/¥0.47/s` · Seedance 2.0 Fast 15s `¥1.10`）
> - ⚡ **REST API**: `https://studio.imzyw.com/api/open/v1` · **16-Tool Hosted MCP**: `https://studio.imzyw.com/api/mcp` · **Live 12h Health**: `https://studio.imzyw.com/api/public/models`
> - 🤖 **24/7 10-Chain USDT/USDC Key Delivery (`+5% Bonus Credits`)**: <https://t.me/YWaveStudioBot>

---

## Prepaid Credit Packs (Never Expire · Auto-Refund on Failed Jobs)

| Pack | Price (USD) | Card Credits | Card Rate | 10-Chain USDT/USDC (+5% Bonus) | Effective USDT/USDC Rate |
| :--- | ---: | ---: | ---: | ---: | ---: |
| **Trial Pack (`trial`)** | `$5` | `24 Credits` | `$0.2083/cr` | `25 Credits` | `$0.2000/cr` |
| **Starter Pack (`starter`)** | `$15` | `75 Credits` | `$0.2000/cr` | `79 Credits` | `$0.1899/cr` |
| **Creator Pack (`creator`)** | `$39` | `200 Credits` | `$0.1950/cr` | `210 Credits` | `$0.1857/cr` |
| **Studio Volume (`studio` / `studio_usdt`)** | `$89` | `480 Credits` | `$0.1854/cr` | `504 Credits` | **`$0.1766/cr`** |

**Payments**: Bank Card / Apple Pay via Creem (`studio.imzyw.com`), **10-chain USDT/USDC (`+5%` bonus, 0% platform fee: USDT TRC20/BEP20/Arbitrum/Polygon/Solana + USDC Base/Arbitrum/Polygon/Solana/BEP20)**, and Z2U Escrow. Commercial invoices supported (tax borne by buyer).

> **Honest latency trade-off:** Flat-rate pools execute via an **async batch queue (~3–12 minutes)** — ideal for long shots and batch pipelines, **not** 10-second interactive previews.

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
seedance-cost compare -d 30 -r 720P --pack studio_usdt
```

## Commands

```bash
# Compare all eligible 30s 720P routes at Studio USDT (+5%) rate vs GenMagic/PoYo/WaveSpeed/fal.ai
python3 -m seedance_cost_cli compare -d 30 -r 720P --pack studio_usdt

# Check exact 15-second break-even routing (Pro 30s Flat beats Pro Per-Sec at >= 15s)
python3 -m seedance_cost_cli breakeven

# Quote Seedance 2.6 Pro 30s Flat in JSON at $5 Card Trial rate
python3 -m seedance_cost_cli quote seedance-2.6-pro-flat -d 30 --pack trial --format json

# Quote HappyWan 45s Flat 1080P
python3 -m seedance_cost_cli quote happywan-flat -d 45 -r 1080P --pack studio_usdt

# Require reference-video support (excludes flat no-ref routes)
python3 -m seedance_cost_cli compare -d 30 -r 720P --ref-video

# Print a duration cost matrix (10s to 60s)
python3 -m seedance_cost_cli matrix -r 720P
```

## Live Model Catalog (2027-01-01 · Studio USDT `+5%` `$0.1766/cr`)

| Model | Model ID | Spec | Credit Price | Approx. USD (USDT) | Stability Tag |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Seedance 2.6 Pro 30s Flat (Stable)** | `model-1797839494588339` | 5–30s, no ref vid | **720P `8.4/clip`** | **`$1.48`** (`$1.75` Card Trial) | `Fastest & Stable` |
| **Seedance 2.6 Flash (Flat Rate)** | `model-392334768842175204` | 4–30s, no ref vid | **480P `3.8` · 720P `5.6`** | **`$0.67 / $0.99`** | `Fastest & Stable` |
| **Seedance 2.6 Flash (Per-Sec)** | `model-392400771926196214` | 4–30s, ref video OK | **480P `0.18/s` · 720P `0.22/s`** | **`$0.032 / $0.039/s`** | `Fastest & Stable` |
| **Seedance 2.6 Pro (Per-Sec)** | `model-392314331259042377` | 10–30s, ref video OK | **720P `0.58/s`** | **`$0.102/s`** | `Fastest & Stable` |
| **MAGI 2.5 Promo (1080P · 30s Flat)** | `model-396365914364173362` | 4–30s, first/last frame + ref vid | **1080P `7.0/clip`** | **`$1.24`** | `Flash pool · May pause` |
| **HappyWan 45s Flat (Stable)** | `model-391156574416556714` | 5–45s, no ref vid | **480P `7.8` · 720P `10.2` · 1080P `12.6`** | **`$1.38 / $1.80 / $2.23`** | `Stable` |
| **HappyWan (Per-Sec)** | `model-388373234946412546` | 10–45s, ref video OK | **480P `0.198/s` · 720P `0.288/s` · 1080P `0.522/s`** | **`$0.035–$0.092/s`** | `Fastest & Stable` |
| **Seedance 2.0 Fast 15s Flat** | `model-380964836437125373` | 4–15s, no ref vid | **720P `2.2/clip`** | **`$0.39`** | `Fastest & Stable` |
| **PixVerse V7** | `model-1797423901545409` | 10–60s single shot | **480P `0.1755/s` · 720P `0.3159/s` · 1080P `0.5265/s`** | **`$0.031–$0.093/s`** | `Fastest & Stable` |
| **Kling 4.5 (Per-Sec)** | `model-390902319505469232` | 4–45s, first/last frame | **480P `0.232/s` · 1080P `0.6815/s`** | **`$0.041 / $0.120/s`** | `Fastest & Stable` |
| **YW Image 2.6 Fast** | `model-102055135080873991` | Keyframe image | **1K `0.04` · 2K `0.06` · 4K `0.10`** | **`$0.007–$0.018/img`** | `Fastest & Stable` |
| **Nano Banana 3** | `model-1796815661017002` | High-fidelity image | **1K `0.39` · 2K `0.52` · 4K `0.78`** | **`$0.069–$0.138/img`** | `Fastest & Stable` |

## Tests

```bash
python3 -m unittest discover -s tests -v
```

## Related Tools

- 📊 [2027 Seedance 2.6 API Pricing Benchmark (GenMagic / PoYo / fal.ai vs YWave)](https://gpt.imzyw.com/guides/seedance-2-6-api-pricing-2027-genmagic-poyo-fal-ai-vs-ywave.html)
- 🌍 [YWave Global Studio (`studio.imzyw.com`)](https://studio.imzyw.com/)
- [ComfyUI Custom Nodes (`ComfyUI-YWave` · Comfy Registry)](https://github.com/yuanweizhang94-crypto/ComfyUI-YWave)
- [n8n Video Automation Workflows (`ywave-n8n-video-workflows`)](https://github.com/yuanweizhang94-crypto/ywave-n8n-video-workflows)
- [YWave Studio Kit (`ywave-studio-kit`)](https://github.com/yuanweizhang94-crypto/ywave-studio-kit)
- [API Starter Kit (`ywave-seedance-api-starter`)](https://github.com/yuanweizhang94-crypto/ywave-seedance-api-starter)
- [MCP Server for Cursor & Claude (`ywave-ai-video-mcp`)](https://github.com/yuanweizhang94-crypto/ywave-ai-video-mcp)
- [Interactive Web Cost Calculator](https://yuanweizhang94-crypto.github.io/seedance-2-5-cost-calculator/)

## License

[MIT](LICENSE)
