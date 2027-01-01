# Cinema Premiere Director 🎬
[English](README.md) | [简体中文](README.zh-CN.md)

**Turn anything into a blockbuster premiere.** Give your Agent a product, an everyday object, or an original joke. It plans a 10-second cinema crowd reaction, asks about your budget when needed, and generates a real video through LeapLark Seedance.

![Real generated example](assets/duck-demo.gif)

[Watch the original 720p Seedance example](examples/duck-premiere.mp4) · [Verified test notes](examples/duck.md)

The rubber duck premiere above is fictional AI-generated material, not real audience footage.

## Install
Clone or [download this repository](https://github.com/BNB-LG/cinema-premiere-director/archive/refs/heads/main.zip), then tell your Agent: “Install the Skill in this folder and use it to create a fictional cinema premiere for my favorite coffee mug.” Codex and other compatible Agent Skill hosts recognize `SKILL.md`; use the host's own installation instructions. For hosts supporting project skills, place the whole folder under .agents/skills/ or follow the host’s installation guide. No separate paid Skill subscription is required. Actual video generation requires model credits.

## How it works
1. Describe your subject in your own words.
2. Pick a timed storyboard and a video model/budget if needed.
3. Connect LeapLark securely via the official [integration docs](https://leaplark.ai/docs/ai.json). Use the Agent's connected video tool or the included portable text-to-video helper. Never paste your API key into chat.
4. Confirm generation. Check the actual result and export a vertical clip.

[Full Skill](SKILL.md) · [API workflow](references/leaplark.md) · [Model prices](https://leaplark.ai/models/)

## Pricing and scope
The actual example used Seedance 2.0 Mini, 720p, 10 seconds, on LeapLark. At the verified catalog rate it was estimated at about $0.289 (actual net charge not independently verified). Prices change. The Skill calls a public catalog for a fresh estimate and never starts a paid job without authorized scope. The included CLI is text-to-video; reference-media generation requires a compatible host/provider tool.

No copied trend clips or soundtracks. Use original or authorized material and clearly label fictional AI content. No claim of guaranteed views, virality or actual endorsements.

## Reproduce the workflow

For a portable offline plan: `python3 scripts/premiere.py plan --subject "a rubber duck in a red cape" --out request.json`. Follow the [API workflow](references/leaplark.md) for optional read-only pricing and a single explicitly authorized job; other models are comparison-only in this CLI. Run `python3 -m unittest discover -s tests` to check the offline mock suite. No real generation occurs during tests. A hard server-side USD limit is not verified; never treat a local quote as one.

The example costs are historical estimates, not an offer. The original video is available as a silent MP4 and the GIF is a lightweight preview. 
