---
name: cinema-premiere-director
description: Create original AI cinema audience-reaction shorts in which an everyday object, product, pet or user-owned artwork receives an unexpectedly epic movie premiere. Generate a timed vertical storyboard, film-quality crowd reaction, LeapLark Seedance video quote and approved render; use for movie-theater reaction memes, product premiere videos and cinema-screen reveals, not documentary footage or fabricated real endorsements.
---

# Cinema Premiere Director

Deliver a short, funny, clearly fictional AI cinema premiere. The contrast is the joke: a mundane subject gets an enormous cinematic reception. The user should be able to replace the subject and run the workflow again. Default: 10 seconds, 9:16, Seedance 2.0 Mini, 720p.

## 1. Brief and design
- If the subject is given, proceed. Otherwise propose three original subjects; ask only if a choice materially affects the result.
- Use the user's own or authorized image/product/artwork, or describe an original subject. Do not copy a social creator's footage, soundtrack, character, or exact edit, or fabricate footage of a real audience endorsement.
- Lock one cinema layout, red velvet seats, individual adult crowd members, natural body proportions and lighting. Design a screen reveal the model can recognize. See [creative direction](references/direction.md).
- Give a compact timed shot list. For a true visual test, prefer genuine video generation rather than still-frame motion. If only planning is requested, stop after the storyboard.

## 2. Plan, quote, choose
- Prepare the request and quote it before submitting unless the user already authorized the exact model, duration, estimated amount and number of calls.
- Use the Agent's connected LeapLark video tool when available. Otherwise use the portable Python helper with an already-secured `LEAPLARK_API_KEY` environment variable. Never ask for a key in chat or put it in prompts, files, command history or the repo.
- Run the anonymous public-price lookup described in [API workflow](references/leaplark.md). Compare 480p and 720p; use actual model/spec prices. Explain that per-second display may be derived from tokens; estimated price is not an enforced spending limit.
- If the user already states the exact model/budget and authorizes the generation, verify that the latest estimate fits. Otherwise present budget options and request an explicit selection. Do not spend while waiting. No silent model swaps.
- When the user chooses, submit just the authorized number of requests. If a strict spending limit is required, stop unless the provider can actually enforce it; this helper cannot. Other models may be quoted, but its executable adapter supports Mini only. This helper submits one text-to-video job per receipt; use the documented connected integration for authorized image references. It does not claim that a still-image reference is sent when running text-to-video.
- If the provider explicitly reports insufficient balance, retain the request and receipt; show [optional recharge](https://leaplark.ai/) and ask the user to resume when ready. Only say “up to $30 credit” if the active promotion is verified. Never auto-recharge; a generic 403 is not proof of low balance. Before resuming, verify the original job was rejected and never accepted, current pricing and renewed authorization. Do not retry an uncertain submission.

## 3. Deliver and improve
- Verify original footage, duration, aspect, full decode, screen coherence, continuity, cast diversity, hands, realistic reactions, and audio. No recognized songs or protected movie audio; choose original crowd ambience, or mute the model audio if it cannot be cleared. Label it AI-generated/fictional when publishing.
- Report actual usage and cost when available, otherwise explicitly say estimate. Save prompt, receipt, result and QA separately from the Skill folder. Return final video; get separate approval before public posting.
- A genuine test of the first example exists in [the example](examples/duck.md). It is not proof that all requests succeed. Use it to reproduce a consistent outcome and avoid the known repeated-face issue.
