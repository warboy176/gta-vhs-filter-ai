# GTA, but it looks like a dying VHS tape - the free version

An Instagram post went around this week: GTA footage run through Higgsfield's "VHS tape" filter, tied to a 65%-off annual-plan push and a GTA 6 giveaway hook. The effect itself is scanlines, chromatic aberration, static, and flicker — the same analog-TV look video editors have faked with plain image processing for twenty years. It does not need a subscription, and it does not need a black box.

So I rebuilt it. `gta-vhs-filter-ai` is a small Python tool that reads any video frame by frame and burns in four effects — scanlines, red/blue channel drift, blurred noise, and brightness flicker — with one `--intensity` dial from 0 to 1. It also burns a short camcorder-style label into the corner, like "BE KIND, REWIND." That label can come from a canned list or, if you want, from a local Ollama model — the only part of this that touches an LLM at all, and it's cosmetic.

What it is not: it's not a diffusion model repainting your footage, it doesn't need a GPU, and it has nothing to do with GTA specifically — point it at any clip. There's a synthetic demo scene built in so you can see it work without needing real gameplay footage at all.

Code, README, and a selftest that proves the filter actually changes pixels (and that intensity 0 is a true no-op) are here:
https://github.com/warboy176/gta-vhs-filter-ai

Everything in that repo is free and stays free. If something in this space turns out to actually be worth building properly — real-time processing, a GUI, batch rendering for a whole channel's back catalog — a paid V2 happens then, and only then, as its own separate thing. Not before. Not as a bait-and-switch on code that already works.

This is the whole model: somebody sells a subscription for something open tools already do. I show the free version works, and move on to the next one.

Witness me.
