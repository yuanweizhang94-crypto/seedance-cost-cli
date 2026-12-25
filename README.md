# seedance-cost-cli

> **New — No-Login Browser Studio & Global API (40+ Models):** Try **Seedance 2.6, Kling 4.5, Meta Muse Video 2, PixVerse V7 (60s), HappyWan (45s) & 4K Upscaler** directly in your browser (pure English, no China phone, credits never expire, auto-refund on failures) → **[Open YWave Studio](https://studio.imzyw.com/?utm_source=github&utm_medium=readme&utm_campaign=seedance_cli)** · API Base: `https://studio.imzyw.com/api/open/v1` · **[Get Prepaid Key (USDT / PayPal)](https://ai.gptyw.pro/video-api.html?utm_source=github&utm_medium=readme&utm_campaign=seedance_cli)** · **[Z2U Storefront (Card / Global Wallets)](https://www.z2u.com/shop/ywshop)**

Zero-dependency Python CLI for estimating and comparing AI video & image generation costs across **Seedance 2.6**, **HappyWan (Wan 4.0, up to 45s)**, **PixVerse V7 (up to 60s)**, **Kling 4.5 (up to 45s)**, **MiniMax-H3**, **Banana 3 (`香蕉 3`)**, **Magic MJ**, and **LJ image2.6** against official **Volcengine** and **Alibaba Cloud Bailian** reference rates.

All arithmetic uses exact integer micro-yuan (`1,000,000 = ¥1.00 CNY`) with zero floating-point drift and zero third-party dependencies.

- Live model catalog: [yw.ljvideo.cn/models](https://yw.ljvideo.cn/models)
- Login-free Markdown API docs: [yw.ljvideo.cn/api-docs](https://yw.ljvideo.cn/api-docs)
- Interactive web calculator: [seedance-2-5-cost-calculator](https://yuanweizhang94-crypto.github.io/seedance-2-5-cost-calculator/)
- Multi-protocol API starter: [ywave-seedance-api-starter](https://github.com/yuanweizhang94-crypto/ywave-seedance-api-starter)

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

### Commands

```bash
# Compare eligible video models for a 30s 720P clip (default)
python3 -m seedance_cost_cli compare -d 30 -r 720P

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

# Quote a single model by slug or live model ID
python3 -m seedance_cost_cli quote model-388373234946412546 -d 45 -r 1080P
python3 -m seedance_cost_cli quote magic-mj -r 2K -n 3
```

### Verified Public Retail Rates (2026-12-23, `1 Credit = ¥1 CNY`)

| Model | Live Model ID | Billing / Spec | Rates (CNY) | Official Reference |
| :--- | :--- | :--- | :--- | :--- |
| Seedance 2.6 Flash (Per-Second) | `model-392400771926196214` | 4–30s, ref same price | 720P ¥0.115/s | Volcengine ~¥1.51/s (>80% off) |
| Seedance 2.6 Flash (Per-Run) | `model-392334768842175204` | 4–30s, no ref (`>=25s` breakeven) | 720P ¥2.875/run | Volcengine ~¥45.30 (30s) |
| Seedance 2.6 Flagship (Per-Second) | `model-392314331259042377` | 10–30s (*`MAINTENANCE` 2026-12-23*) | 720P ¥0.3335/s | Volcengine ~¥1.51/s |
| Seedance 2.6 Super Deal (Per-Run) | `model-1797839494588339` | 5–30s (30 ref imgs + 10 ref vids + 10 ref audios, `>=16s` breakeven) | 720P ¥5.175/run | Volcengine ~¥45.30 (30s) |
| Seedance 2.6 Flagship (Per-Run, no-ref) | `model-392326527665961837` | 4–30s (no ref video) | 720P ¥8.625/run | Volcengine ~¥45.30 (30s) |
| HappyWan Special (Per-Second) | `model-388373234946412546` | 10–45s | 480P ¥0.092/s · 720P ¥0.161/s · 1080P ¥0.2875/s | Bailian (69%–76% off) |
| HappyWan Per-Run (no-ref) | `model-391156574416556714` | 5–45s (`>=33s` breakeven @ 720P) | 480P ¥3.45/run · 720P ¥5.175/run | Bailian ¥27.00 (45s 720P, 81% off) |
| PixVerse V7 Special | `model-1797423901545409` | 10–60s ultra-long | 480P ¥0.115/s · 720P ¥0.207/s · 1080P ¥0.345/s | ~¥0.90/s 1080P (~62% off) |
| Kling 4.5 | `model-390902319505469232` | 10–45s (480P draft → 1080P final) | 480P draft ¥0.184/s · 1080P ¥0.6325/s | — |
| MiniMax-H3 | `model-1793543789907796` | 768P 15s fixed | ¥0.65/run | — |
| Banana 3 (`香蕉 3`) | `model-1796815661017002` | Single image (up to 9 ref imgs) | 1K ¥0.345 · 2K ¥0.46 · 4K ¥0.69 | — |
| Magic MJ | `model-389365808612900864` | 4-image grid (*verify live status*) | 1K ¥0.575 · 2K ¥0.92 | — |
| LJ image2.6 | `model-1793885493943591` | Single image | 1K ¥0.05 · 2K ¥0.075 · 4K ¥0.125 | — |

Platform notes: No business license or invite code, ¥10 min top-up, non-expiring credits, auto-refund on failures, 5% lifetime referral rebate, and 3 API protocols (Native `/api/open/v1`, New API `/api/compat/v1`, Volcengine Ark `/api/compat/v3`).

*Always verify live prices and route availability via [yw.ljvideo.cn/models](https://yw.ljvideo.cn/models) before submitting production jobs.*

### Tests & PyPI Packaging

```bash
python3 -m unittest discover -s tests -v
```

`pyproject.toml` is PEP 621 compliant and ready for PyPI publishing (`python3 -m build && twine upload dist/*`).

---

## 中文

零依赖 Python 命令行成本估算工具，对比 **Seedance 2.6（全 5 档）**、**HappyWan（万相 4.0，最长 45s）**、**PixVerse V7（最长 60s）**、**Kling 4.5（最长 45s）**、**MiniMax-H3**、**Banana 3（香蕉 3）**、**Magic MJ**、**LJ image2.6** 的公开零售价与**火山方舟 / 阿里云百炼**官方参考价。内部全程采用精确整数微元（`1,000,000 = ¥1.00`）计算，无浮点误差、无第三方依赖。

### 快速使用

```bash
git clone https://github.com/yuanweizhang94-crypto/seedance-cost-cli.git
cd seedance-cost-cli

# 默认对比 30s 720P 视频模型
python3 -m seedance_cost_cli

# 对比 45s 720P（含阿里云百炼官方参考价对比）
python3 -m seedance_cost_cli compare -d 45 -r 720P --format markdown

# 查看按秒 vs 按条精确省钱拐点
python3 -m seedance_cost_cli breakeven

# 仅筛选支持参考视频的路线
python3 -m seedance_cost_cli compare -d 30 -r 720P --ref-video

# 单独测算出图/四宫格模型费用
python3 -m seedance_cost_cli quote lj-image-2.6 -r 4K -n 10
```

- 实时模型广场：[yw.ljvideo.cn/models](https://yw.ljvideo.cn/models)
- 免登录 Markdown API 文档：[yw.ljvideo.cn/api-docs](https://yw.ljvideo.cn/api-docs)
- 网页交互计算器：[seedance-2-5-cost-calculator](https://yuanweizhang94-crypto.github.io/seedance-2-5-cost-calculator/)
- 多协议 API 模板：[ywave-seedance-api-starter](https://github.com/yuanweizhang94-crypto/ywave-seedance-api-starter)

## License

[MIT](LICENSE)
