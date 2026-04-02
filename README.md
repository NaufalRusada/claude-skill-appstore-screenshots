# App Store Screenshots

A Claude Code skill that generates high-converting App Store screenshots for your iOS/iPadOS app. It analyzes your app's codebase, discovers the core benefits that drive downloads, and creates professional ASO-optimized screenshot images using a two-stage pipeline: deterministic scaffolding + AI enhancement via Nano Banana Pro (Gemini).

## What It Does

1. **Benefit Discovery** — Deeply analyzes your app's codebase, UI flows, and features to identify the 3-5 core benefits that will drive the most downloads. Asks targeted questions to fill gaps. Iterates with you until the headlines are conversion-optimized.
2. **Screenshot Pairing** — Reviews your simulator screenshots, rates each one (Great / Usable / Retake), and pairs the best screenshot with each benefit. Coaches you on retakes when needed.
3. **Generation** — Creates polished App Store screenshots using a two-stage process:
   - **Stage 1**: `compose.py` deterministically renders the scaffold — correct text, device frame, and simulator screenshot composited together
   - **Stage 2**: Nano Banana Pro (via Gemini MCP) enhances the scaffold with a photorealistic device frame, breakout elements, and visual polish
   - Generates 3 versions per benefit so you can pick the best one
4. **Showcase** — Generates a side-by-side preview image of all approved screenshots

Progress is saved to Claude Code's memory system at every phase — you can close the conversation and resume exactly where you left off.

## Supported Devices

| Device | Canvas Size | Flag |
|--------|-------------|------|
| iPhone 6.9" (default) | 1320 × 2868px | `--device iphone` |
| iPhone 6.7" | 1290 × 2796px | `--device iphone` |
| iPhone 6.5" | 1242 × 2688px | `--device iphone` |
| iPad 12.9" | 2048 × 2732px | `--device ipad` |

When you run the skill, it will ask whether you want to generate for iPhone, iPad, or both.

## Installation

### 1. Add the skill to Claude Code

```bash
claude install-skill github.com/NaufalRusada/claude-skill-appstore-screenshots
```

### 2. Install Python dependencies

```bash
pip install Pillow
```

### 3. Font (automatic)

The skill uses **SF Pro Display Black** if installed. If not, it automatically downloads **Inter Black** — no manual setup needed.

To get the best results, optionally install SF Pro Display Black from [Apple's developer fonts](https://developer.apple.com/fonts/). Place it at:

```
/Library/Fonts/SF-Pro-Display-Black.otf
```

### 4. Set up Gemini MCP (for AI enhancement)

The generation phase requires [@houtini/gemini-mcp](https://www.npmjs.com/package/@houtini/gemini-mcp) configured as an MCP server in Claude Code:

```bash
npm install -g @houtini/gemini-mcp
```

Add to your Claude Code MCP config (`~/.claude/settings.json`):

```json
{
  "mcpServers": {
    "gemini": {
      "command": "npx",
      "args": ["@houtini/gemini-mcp"],
      "env": {
        "GEMINI_API_KEY": "your-api-key-here"
      }
    }
  }
}
```

Get a free Gemini API key at [aistudio.google.com](https://aistudio.google.com/apikey).

## Usage

From within your app's project directory, run:

```
/appstore-screenshots
```

The skill will guide you through each phase interactively. At the start of each session, it checks memory and shows you exactly where you left off so you can resume without redoing any work.

## How It Works

### Scaffold → Enhance Pipeline

Rather than generating screenshots from scratch (which produces inconsistent results), the skill uses a two-stage approach:

1. **compose.py** creates a deterministic scaffold with exact text positioning, device frame, and your simulator screenshot composited inside — pixel-perfect every time
2. **Nano Banana Pro** (via Gemini MCP) enhances the scaffold — replacing the placeholder frame with a photorealistic iPhone/iPad mockup, adding breakout elements that pop key UI panels out of the device, and applying professional visual polish

The first approved screenshot becomes the **style template** for the entire set. Every subsequent screenshot is enhanced to match it — ensuring a cohesive, professional look when viewed side-by-side in the App Store.

### Output Structure

```
screenshots/
  01-benefit-slug/          ← working versions for benefit 1
    scaffold.png            ← deterministic compose.py output
    v1.jpg, v2.jpg, v3.jpg  ← AI-enhanced versions
    v1-resized.jpg, ...     ← cropped to exact App Store dimensions
  02-benefit-slug/
    ...
  final/                    ← approved screenshots, ready to upload
    01-benefit-slug.jpg
    02-benefit-slug.jpg
  showcase.png              ← side-by-side preview of the full set
```

The `final/` folder is the only one you need — it contains one approved, App Store-ready screenshot per benefit, at exact Apple dimensions.

## Files

| File | Purpose |
|------|---------|
| `SKILL.md` | The skill prompt — defines the full multi-phase workflow |
| `compose.py` | Deterministic scaffold generator — supports `--device iphone` (default) and `--device ipad` |
| `generate_frame.py` | Generates the iPhone device frame template |
| `generate_frame_ipad.py` | Generates the iPad 12.9" device frame template |
| `showcase.py` | Generates the side-by-side showcase image |
| `assets/device_frame.png` | Pre-rendered iPhone device frame template |
| `assets/device_frame_ipad.png` | Pre-rendered iPad 12.9" device frame template |

## License

MIT
