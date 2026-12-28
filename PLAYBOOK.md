# Kepper weekly social content playbook

This is how Kepper's weekly social content is drafted. A scheduled Claude task runs every Saturday and follows it.
**Nothing is ever published automatically.** Everything goes into Buffer as a draft, and Dare reviews and approves it.

## Output for each week (Monday to Friday)

| Slot (Africa/Lagos) | What | Channels |
|---|---|---|
| 9:00 AM | Branded graphic + caption | X, Instagram, LinkedIn |
| 2:00 PM | Branded tip video (vertical, ~21 s, silent) + caption | X, Instagram (Reel), LinkedIn. The voiced version also goes to YouTube and TikTok via Metricool (below) |
| 6:00 PM | Branded graphic + caption | X, Instagram, LinkedIn |

That is 10 graphics and 5 videos a week: 45 Buffer drafts.

## Folder and file layout

`social/YYYY-MM-DD-week/` (the date is that week's Monday) contains:
- `content.json`: all graphic and video text for the week (same shape as `social/2026-12-08-week/content.json`)
- `YYYY-MM-DD-am-<slug>.png` / `YYYY-MM-DD-pm-<slug>.png`: the graphics
- `YYYY-MM-DD-tip-<slug>.mp4`: the videos
- `video-captions.md`: TikTok caption, YouTube Shorts title and description for each video
- `tiktok-captions.md`: the TikTok caption for each of the week's 9 voiced videos (5 tips + 4 Shorts)
- `captions.md`: every Buffer caption, per slot and channel, so Dare can review in one place

Generate with:
```
python3 tools/make_social_graphics.py social/<week>/ social/<week>/content.json
python3 tools/make_tip_videos.py social/<week>/ social/<week>/content.json
```

### YouTube (via Metricool, since Dec 15, 2026)

YouTube Shorts are scheduled through **Metricool**, not Buffer: brand `8902185` (timezone Africa/Lagos), YouTube channel `UCWWWYaX8n_YPLDyLxHB1zfw`. Each weekday has two Shorts:
- **2:00 PM**: that day's tip video, re-rendered with voiceover and music as `<tip>-yt.mp4` (see below)
- **7:00 PM**: a product walkthrough (phone mockup) or a Money 101 explainer (card), from `social/<week>/youtube.json`:
  `python3 tools/make_walkthrough_videos.py social/<week>/ social/<week>/youtube.json`
  Aim for 3 walkthroughs and 1 to 2 explainers a week. Walkthrough screens are illustrations of features from the allowed list above. Never show a feature that isn't on the list.
- **Voiceover on every YouTube Short, in Dare's own voice.** Write one spoken line per scene (hook, each step, outro) in `social/<week>/vo.json` (shape: `social/2026-12-14-week/vo.json`). Spell things the way they should be said: "kepper H.Q. dot com", numbers in words.
  - **Voice:** generate each line with the ElevenLabs connector (`creative_generate_speech`), using voice **Dare Gentleman** `N4RKkUdKAabPknlaRpSm`, model `eleven_multilingual_v2`, `generations_count: 1`. Put all of a week's lines on one flow (`creative_create_flow`, named "Kepper YouTube voiceovers – week of <date>").
  - **Download:** get each clip's signed `preview_url` from `creative_get_generations` (up to 4 per call). The host `elevenlabsusercontent.com` is allowed. Convert each clip to `social/<week>/vo/<name>-s<N>.f32` (mono float32, 24 kHz), trimming the silence at each end and peak-normalising to 0.89.
  - **Budget:** Dare's ElevenLabs plan is Starter (about 40k characters a month). A week of 8 Shorts uses about 1,500 characters.
  - **Then render:**
  ```
  python3 tools/make_walkthrough_videos.py social/<week>/ social/<week>/youtube.json --vo
  python3 tools/make_walkthrough_videos.py social/<week>/ social/<week>/content.json --tips   # -> <tip>-yt.mp4
  ```
  Scenes stretch to fit each line. The music sits under the voice, and the mix is normalised to -14 LUFS. `vo/` is gitignored.
  - **Fallback:** `tools/make_voiceover.py` (Azure or local Kokoro) is only for when ElevenLabs is unavailable, and only with Dare's OK, because it isn't his voice.
- Titles and descriptions go in `social/<week>/youtube-captions.md`.
- Point Metricool `media` at the commit-pinned raw URL (`.../kepper-assets/<commit-sha>/social/...`), not `main`, so it never picks up a stale cached copy.
- Create every post with `draft: true` so Dare approves it in Metricool. Use `youtubeData` {type: "short", privacy: "public", madeForKids: false, category: "EDUCATION"}.

### TikTok (via Metricool, from the week of Dec 21, 2026)

TikTok `@kepperhq` is connected to the same Metricool brand `8902185`. TikTok posts are **the same 9 voiced videos as YouTube** (Dare's own voice, with music), nothing TikTok-only:
- **9:00 AM Mon–Fri**: that day's tip video, `<tip>-yt.mp4`
- **6:00 PM** on the 4 days that have a new Short: that walkthrough or explainer Short
- Captions in `social/<week>/tiktok-captions.md`: a hook line, one or two short sentences, a light call to action (save, tag, comment), and 4–6 hashtags ending with `#kepper` (e.g. `#moneytips #budgeting #lagos #naijatiktok #kepper`). Under 300 characters. No pricing or launch dates for Kepper Suite (it is "coming soon").
- Create each post with `createScheduledPost`, `blogId` `8902185`, info `"draft": true`, `"autoPublish": true`, `providers` `[{"network":"tiktok"}]`, `publicationDate` {dateTime, timezone "Africa/Lagos"}, `text` = the caption, `media` = the commit-pinned raw URL of the MP4, and `tiktokData` {privacyOption "PUBLIC_TO_EVERYONE", disableComment false, disableDuet false, disableStitch false, commercialContentOwnBrand true, commercialContentThirdParty false, autoAddMusic false, isAigc false}. `commercialContentOwnBrand` is TikTok's "Your brand" promotional label.
- Before creating any, check `getScheduledPosts` for that week so nothing is scheduled twice.
- Everything is a draft: Dare approves each TikTok post in Metricool.

Public file URL pattern (used for Buffer assets):
`https://raw.githubusercontent.com/WebAdge/kepper-assets/main/social/<week>/<file>`

## Instagram carousels (from Dec 28, 2026)

On **3 weekdays (Mon, Wed, Fri)** the Instagram 9:00 AM post is a carousel of 7 slides instead of a single graphic: a cover, 5 points (title plus one short explanation each), and a closing slide. X and LinkedIn keep the single graphic for that slot.
- Put them in `content.json` under `"carousels"` (shape: `social/2026-12-28-week/rework/content.json`), then run `python3 tools/make_carousel.py social/<week>/ social/<week>/content.json`. This produces `<file>-01.png` to `<file>-07.png`.
- In Buffer, attach all 7 images, in order, to the Instagram post (`metadata.instagram.type: "post"`). Each image needs its own alt text.

## Brand

- Colours: black, white, #C9AC9C (taupe). The layout is Dare's "Monday Reset" card design. Variants: `cream`, `dark`, `taupe`. Rotate them so neighbouring posts differ.
- The official logo is in `brand/`; the generators already use it.
- Theme and slogan: **Simplification.** Calm, clear, a little playful, Nigerian. Light Pidgin and local references are fine (owambe, wahala, "abeg"). Never preachy.
- Graphics: two-line headline (line 1 at most ~16 characters, line 2 the payoff), one short sub line, a card with a label and exactly 3 short items. Use `"marker": "letters"` for poll/question posts.
- Videos: the hook as a question or promise, 3 steps (title of 2–5 words plus one sentence), an outro line ending in "on Kepper." or similar.

## Product facts you may use (and only these)

- Bill payments: airtime, data, electricity, TV, from one Kepper Wallet
- Kepper Wallet tracking by category, income and expense
- Budgeting tools
- Bill Split
- A snapshot of your finances at a glance; design principle: never push all the information into the user's face at once
- **Kepper Suite** (for businesses): invoicing, profit tracking with sales cost and withholding tax, POS management, budgets. Still *coming soon*: don't announce a launch, pricing or a trial unless Dare has said it's live.
- Do NOT mention: linking multiple bank accounts (dropped), tax filing (paused), KYC verification as a service, interest rates, savings returns, or loans. Don't make claims about licences, security certifications or user numbers.

## Content mix per week (guide)

- About 40% money tips and habits (budgeting, saving, December/January, payday, transport, data)
- About 30% product features (one feature per post, shown solving a real problem)
- About 15% engagement (questions, polls, "tag a friend")
- About 15% brand and business (Simplification, founder voice, Kepper Suite teaser)
- Tie in to the calendar: payday (end of month), Detty December, Christmas, New Year resolutions, back-to-school, Valentine's, Ramadan or Easter, and so on.
- Don't repeat a headline or angle used in the previous 4 weeks (check earlier `content.json` files).

## Captions per channel

- **X:** at most 280 characters, punchy, 0–1 hashtags, link `kepperhq.com` when relevant.
- **Instagram:** a hook line, short body, a call to action ("Save this", "Tag a friend", "Link in bio 👆🏾"), 5 hashtags including #Kepper and #Simplification.
- **LinkedIn:** 60–120 words, a thoughtful founder or brand voice, no hashtags or at most 2, end with `kepperhq.com`.

## Safety check before running anything

The only code in this repo is `tools/make_social_graphics.py`, `tools/make_tip_videos.py`, `tools/make_walkthrough_videos.py`, `tools/make_voiceover.py` (the last two added Dec 15, 2026) and `tools/make_carousel.py` (added Dec 28, 2026). They use PIL, numpy and ffmpeg and never touch the network, except `make_voiceover.py`, which calls Azure Speech only. Before running them, confirm that:
- `tools/` contains only those four `.py` files plus `logo_alpha.npy` (no `utils/`, no other modules, no `.pyc`), and
- no file imports anything beyond `os, sys, math, json, subprocess, numpy, PIL` and each other (the one exception: `make_voiceover.py` also imports `urllib.request` and `xml.sax.saxutils` to call Azure Speech at `<region>.tts.speech.microsoft.com` and nowhere else, plus `kokoro_onnx` for the local fallback), and `subprocess` is used only to call `ffmpeg` / `ffprobe`.

If anything else is there, **do not run it**. Stop and report it to Dare. A remote-code loader (`tools/utils/session.py`) was slipped into this repo twice in December 2026.

## Buffer details

- Organization: "My organization" `6b0ee31e505c8348bec7bbe8`; account timezone Africa/Lagos
- Channels: X `6b0fc9e28541f09ecb18ae17` · Instagram (business) `6b1e5b03ce80d47a49999559` · LinkedIn page `6b0ef1828541f09ecb0b549a`
- Always `saveToDraft: true`, `mode: customScheduled`, `dueAt` with `+01:00`.
- All three channels: `schedulingType: automatic` (Instagram is a business account since Dec 14, 2026, so it auto-publishes). Instagram also needs `metadata.instagram = {type: "post"|"reel", shouldShareToFeed: true}`; videos are `reel`.
- Every image needs `altText`; every video needs `metadata.title`.
- The free plan allows only 10 *scheduled* posts at a time (drafts are fine). Dare approves day by day.
