# Content pipeline: PulsEdge Instagram + Aditya's LinkedIn

Two channels, two voices, one production system. Claude drafts and renders on a fixed rhythm. Aditya approves and posts. Nothing is posted automatically.

## The two channels

| | PulsEdge Instagram (@pulsedge.in) | Aditya Sawant, LinkedIn |
|---|---|---|
| Voice | The brand. Descriptive and plain-English. No personal names or views. | First person, analyst. A clear thesis and "My read". |
| Look | Dark, IBM Plex, red/green/amber tags, "PULSEDGE · EXPLAINED" mark | White research note: navy and sky blue, serif headlines, numbered exhibits, hairline rules |
| Reader | Retail investors who are fairly new to markets | Market professionals and serious investors |
| Goal | Reach (reels), saves (carousels), sign-ups (bio link to the terminal) | Authority, saves, profile views, conversations |
| Rule | | Don't mention PulsEdge on LinkedIn until Aditya decides to introduce it |

## Weekly rhythm

**How we work (Aditya, 15 Dec):** ask before making. Each run pitches 2–3 ideas (hook, format, verified numbers, post day) and builds only what Aditya picks: script plus 2–3 key frames for sign-off first, then the final render. Every piece must be informative and creative, not a generic explainer.

**Instagram: 2–3 feed posts a week**
- **Feedback (Aditya, 21 Dec):** the FD Part 2 reel felt amateur: it played like a slideshow (the same layout every scene, things just popping in, a synthetic voice, thin music). The PPF-rate, money-calendar and "2026 receipt" pitches didn't stop his scroll. He wants big-picture market stories (the year in markets, where we're headed), each told through one strong visual idea. "Where we're headed" = signposts to watch, never forecasts. Ideate first; build only after he picks.
- **Short and simple (Aditya, 15 Dec, overrides older notes):** made for a layman scrolling Instagram.
  - Carousels are 3–6 slides at most, told as a story: hook, setup, twist, reveal, one takeaway.
  - One idea and one big number per slide, about 25 words at most. Big visual on every slide (a large icon or emoji, or a simple bar). Plain words: no jargon such as "CFPI", "real return" or "slab" unless it's explained in five words.
  - Sources and the disclaimer go in one small line on the last slide plus the caption. The footer stays on every slide.
  - Reels: 20–30 s, the same 5-beat story, big on-screen captions, one number per scene, a voice that sounds human.
  - Reference: `carousel/fd-vs-kitchen-story.html`. The 8-slide `fd-vs-kitchen.html` is the "too much data" example.
- **Imagery (Aditya, 15 Dec):** no emoji, no neon glows, no AI-generated pictures. Use flat vector infographics where the picture carries the number, e.g. a bag filled to the exact share or a coin with the exact slice cut out. Sample: `carousel/fd-story-infographic-sample.html` (light cream and dark versions; Aditya picks).
- **Reels safe zones (Aditya's reference video, 15 Dec):** on a 1080×1920 reel, keep all text and key visuals out of these areas:
  - the top 220px (Reels header)
  - the bottom 440px (username, caption, audio)
  - the right 150px (like/comment/share buttons)

  Captions go in the middle of the frame. Sources and the disclaimer go in the post caption or above y=1480, never in the bottom band. (The 14 Dec onion reel broke this: its source line sat under the caption overlay and its stat boxes ran under the buttons.)
- **Sound (Aditya, 16 Dec):** voice = Kokoro `af_heart` with paced delivery (each phrase has its own speed and pause, slower on reveals, a beat before punchlines; see `data-reel/fd-vs-kitchen/speak.py`) and the voice chain in `sound.py` (warmth, de-ess, gentle compression, a touch of room). Music = the lo-fi keys bed (`beds.py`, 80 bpm, Am9–Fmaj9–Cmaj9–Em11), ducked under the voice. The old major-key plucks were "very childish": don't use them. Keep effects few and quiet (a soft whoosh on scene changes, one hit on the reveal). Other options he heard: `sound-check/` (Bella, Michael voices; cinematic-pulse bed).
- **Money-moves content (Aditya, 16 Dec):** people want "so how do I beat this?" after a problem post. Answer it as education: levers and their catches (Tax / Time / Mix), never "buy X", no return numbers, a SEBI-registered-adviser line. Run it as a series: Part 1 ends with a "Part 2 is next" teaser.
- Look (Aditya, 15 Dec): professional. Flat dark background, one accent colour, green/red/amber only on numbers, report-style tables, bars that start at zero, a source line on every slide. Reference: `carousel/fd-vs-kitchen.html`.
- Style (Aditya, 5 Dec): tell each post as a story. Open with a mystery or a moment ("Someone spent ₹5,200 crore a day…"), reveal, explain in plain words, end on a cliffhanger. The hook matters most.
- Mon or Tue: carousel, "PulsEdge Explained". The week's market story, or the week ahead.
- Wed or Thu: reel. A data reel (money moves, a big index move, then vs now) or a product use-case reel.
- Weekend: share the week's posts to Stories and file them in highlights. "Explained" holds market posts; "How to" holds product videos.

**LinkedIn: paused (Aditya, 15 Dec).** Instagram only for now. Don't pitch or draft LinkedIn pieces until Aditya says to start. The plan below applies once it restarts.

**LinkedIn: 1 post a week, alternating**
- Week A: a "Decoded" research note. A 5-slide PDF carousel with a thesis, 3–5 exhibits, signposts and "My read".
- Week B: a text post with one exhibit, e.g. "The number that matters this week" or "Then vs now".
- Event weeks (RBI, Fed, Budget, big results): a short note after the event, in place of that week's post.

## Pillars

| Instagram | LinkedIn |
|---|---|
| 1. Market Explained: the week's story in 6–8 slides | 1. Decoded: a thesis-led research note |
| 2. Money moves: FII/DII flows, block and bulk deals, index moves (data reels) | 2. The number that matters: one chart, one take |
| 3. Learn the market: what a bulk deal, the repo rate or VIX is (carousels) | 3. Then vs now: historical context for today's move |
| 4. Use PulsEdge: routines and features (reels, the "How to" highlight) | 4. Event notes: before and after RBI, Fed, Budget |

## Production runs (Claude, scheduled)

**Sunday, about 5:45 PM IST: plan and draft the week**
1. Read this playbook, the calendar below, and any changes Aditya asked for.
2. Gather the facts:
   - PulsEdge data on origin/master: `pulsedge/data/feed.json`, `flows.json`, `premarket.json`, `prices.json`.
   - Official and press sources: NSE, NSDL, RBI, MoSPI, IMD, NOAA, US Treasury.
   - Check every figure against a second source. Leave out any number the sources disagree on.
3. Draft and render:
   - The Instagram carousel (`carousel/`) and its caption.
   - The week's reel script. Voice and render it if vidIQ credits allow (`data-reel/` or `howto/`).
   - The LinkedIn post: text plus one exhibit, or a Decoded PDF (`linkedin/`) in a Decoded week.
4. Run the checklist below. Send every draft with captions and a "post on" day for each.

**Wednesday, about 5:45 PM IST: midweek**
- The reel on the week's biggest story, or a product use-case reel.
- Refresh any draft whose numbers have moved.
- Draft the LinkedIn post if Sunday didn't.

**Event days:** once an RBI, Fed or Budget date is confirmed, the Sunday run schedules a one-off reaction draft for that evening.

## Checklist before anything is sent

- [ ] Never imply PulsEdge's calls predict prices. Its own tracking (track.json, 26 Oct–12 Dec 2026) shows a 47% hit rate at 1 and 5 days, and most of a move happens before the alert reaches readers.
- [ ] Educational only. No buy, sell or "apply" calls, price targets, return scenarios, grey-market premium or allocation sizing. SEBI restricts unregistered individuals from giving recommendations.
- [ ] No forecasts. Use signposts ("what would change the picture") instead.
- [ ] No company logos.
- [ ] Every slide or frame carries the footer disclaimer. Carousels also carry the full disclaimer on the last slide.
- [ ] Every data slide or scene names its source and the date of its figures.
- [ ] Text sizes: at least 20px on carousels and 26px in reels. Reels have burned-in captions.
- [ ] PulsEdge content has no personal name. LinkedIn content has no PulsEdge mention.
- [ ] Frames are pulled from the rendered file and looked at; the layout report is clean.

## Budgets

- **vidIQ voice:**
  - 150 credits a month, renewing on the 26th.
  - Each call costs 28 credits per 1,000 characters, rounded up. That allows about 4 voiced reels a month.
  - Several short scripts can go in one `scriptLines` call.
  - Keep 28 credits in reserve for an event reel.
- **Aditya's time:** about 15 minutes a week to approve and post. Drafts arrive with captions ready to paste.

## Formats and templates (this kit)

| Format | Template | Size |
|---|---|---|
| Instagram carousel | `carousel/pulsedge-carousel.html` | 1080×1350, PNGs |
| Instagram data reel | `data-reel/reel.html` + `cover.html` | 1080×1920, about 30 s, voiced |
| Instagram how-to and use-case reel | `howto/guide.html` + `covers.html` | 1080×1920, 15–30 s, voiced |
| LinkedIn Decoded note | `linkedin/decoded-note.html` | 1080×1350, PDF |
| Highlight covers | flat colour + line icon, "Light" set | 1080×1080 |

## Calendar

Event anchors to date: RBI policy (4 Dec, done) · US Fed (10 Dec, 00:30 IST) · NOAA El Niño update (10 Dec) · November CPI (14 Dec) · Union Budget (1 Feb) · IMD summer outlook (late Feb). Confirm exact dates before scheduling.

| Week | Instagram (PulsEdge) | LinkedIn (Aditya) |
|---|---|---|
| 23–29 Nov | Thu 26: "Your 2-minute market routine" reel (already scheduled) · weekend carousel: "What is a bulk deal?" (the Big money tab, explained) | "The number that matters: 27%". Two weeks of foreign buying reversed about a quarter of ten months of selling. One exhibit. |
| 30 Nov – 6 Dec (RBI) | Before: "RBI week: what to watch" carousel · after: "The repo rate in 30 seconds" reel | Tue 2 Dec: Decoded No. 4, silver ("A deficit is not a floor") · after the RBI decision: event note, text + one exhibit, on the RBI and food-led inflation |
| 7–13 Dec (Fed, NOAA) | Mon 7: "The November receipt" FII story carousel · Wed 9: El Niño story carousel ("4 of 5 hottest years") · Thu 10: "While India slept" Fed reaction reel + NOAA Story frame | Mon 7: the RBI event note (text + exhibit on food-led inflation) |
| 14–20 Dec (CPI) | Mon 14 eve: November inflation reaction reel, continuing the El Niño "vegetable bill" thread · carousel slot: the Fed story carousel if not yet posted (glossary dropped: too generic) | Tue 15: text + one exhibit on November CPI (food vs headline) |
| 21–27 Dec | Year-end story carousel: "2026 in your wallet" | Wed 23: Decoded No. 5, "2026 in five exhibits" |

## What to measure (every Sunday)

- **Instagram:**
  - Reels: reach from non-followers.
  - Carousels: saves and shares.
  - Profile visits → link taps → sign-ups tagged `via=instagram`. This tagging needs the sign-up source change (PR #12) merged.
- **LinkedIn:** impressions, saves, profile views and new followers, and who comments.
- Aditya sends the week's Insights screenshots on Sunday, and that run shifts topics toward what worked.
