# blog-art

Blog header images for solvrlabs.com. Since Dec 2026 every post header is a **clay scene**: one 16:9 stop-motion claymation still, made in ElevenLabs and upscaled on the Mac.

- Files per post, in `blog/images/`: `<slug>-2560.webp` and `<slug>-1280.webp` (the header, used with srcset on the post, the blog card and the Guides cards) and `<slug>.jpg` (1280x720, the og:image / twitter:image link preview).
- `styles/solvr-flow/` and `pieces/blog-headers/` hold the old code-drawn headers. They are now only the fallback (see below).

## Weekly automation

A Claude scheduled task runs every Monday morning on the Mac. It takes the next topic from `blog/topics.json`, makes the clay header, writes the post in the site's format, adds the card to `blog.html` and leaves the changes for review. Push them when you're happy.

Header steps, in order:

1. **Generate one image in ElevenLabs** with `creative_generate_image`: model `gpt-image-2.5-sunburst`, resolution 1K, aspect 16:9, quality high, background opaque, `generations_count` 1, on flow `MAya6c8I2HIpnVIyIx1H` (pass it as `flow_id`), node label `blog <slug>`. Use the prompt template below. Poll `creative_get_flow_run_status` until it finishes.
2. **One generation, never retry.** Do not call the generate tool a second time for any reason, even if the result fails or looks off. Write the credit cost shown in the run result in the run summary (it was 95, then rose to 190 on Dec 12 2026).
3. **Download** the finished image's full-size URL (from the run status or `creative_get_generations`) to a temp file.
4. **Upscale and export:** `node scripts/generate-blog-post.js --header <downloaded.png> <slug>`. This runs Real-ESRGAN x4plus (from `~/Documents/solvr-clay-images/tool`, or `REALESRGAN_DIR`), Lanczos to 2560x1440, and writes the three files above.
5. **Alt text:** put one sentence describing the scene in the topic's `header_alt` field (e.g. "Clay scene: Radar hands Marco a booked job while ..."). The post header uses it; cards keep `alt=""` because their title is next to them.
6. Write the post. Both `scripts/generate-blog-post.js` and a hand-written post use the clay files when `blog/images/<slug>-1280.webp` exists: header `<img>` at the top of the article with the srcset, og/twitter image tags pointing at `<slug>.jpg` (1280x720), and a 16:9 card (`style="aspect-ratio:16/9"`). Copy the markup from any existing post.

**Fallback.** If ElevenLabs can't be reached (connector not signed in, run fails, no credits) or Real-ESRGAN can't run (not on the Mac, binary missing), say so plainly in the run summary, and draw the header the old way: a 1200x630 `blog/images/<slug>.png` from the solvr-flow style, with the 1200/630 card. Never generate a second ElevenLabs image as a fallback. The script picks up `<slug>.png` by itself when there is no clay header.

Old way, by hand (needs Node 18+, Playwright with Chromium, ffmpeg, and DM Sans as a local font):

```bash
SKILL=<path to the animate skill>          # e.g. ~/.claude/plugins/.../animate/skills/animate
node $SKILL/tools/build.mjs blog-art/pieces/blog-headers
node $SKILL/tools/still.mjs blog-art/pieces/blog-headers 0.5 blog/images/<slug>.png
```

## Clay header prompt template

Scene rules

- One scene that shows the post's topic and what it means for the business (money saved, jobs booked, time back, a problem avoided). Different set and props from recent posts.
- 1 to 3 cast members. Competitors or other products appear only as a plain light-grey boxy robot with no markings. No real brands.
- Backdrop: pick one. Light blue #e1ebff, sand #f3e4d0, deep navy #1d264e, Solvr blue #4664d6. Never put Marco on navy; never put Radar on Solvr blue. Rotate so consecutive posts differ.
- Subjects in the middle third, breathing room on all sides. No text anywhere.

Prompt (fill the three slots):

```
Blog post header illustration for a small business website, 16:9 landscape. A stop-motion claymation film still, like a frame from a handmade animated short. Handmade plasticine with visible fingerprints and tool marks, soft matte clay, slightly imperfect rounded shapes, glossy bead eyes, expressive brows. Set: a seamless studio paper sweep in flat {BACKDROP NAME} ({HEX}) filling the whole background, with only the few clay props the scene names. Every prop and set piece uses the same palette: navy #1d264e, blue #4664d6, light blue #e1ebff, sand #f3e4d0, cream white, with coral #e2553a only as a small accent. All props are clay at toy scale. Soft key light from the upper left, gentle soft shadows, shallow depth of field, 50mm lens, warm and playful. Full 16:9 scene. The characters and the main action sit in the middle of the frame with generous breathing room on all sides, so the picture still reads when cropped to a blog card; nothing important near the edges. No text, no letters, no numbers, no logos, no brand names, no watermark anywhere in the image, including on papers, screens, signs, books, boxes and calendars.

Characters (keep exactly as described): {PASTE ONLY THE CAST USED}

Scene: {ONE OR TWO SENTENCES: who does what with which props}
```

Cast (paste as written):

- Marco: a friendly Latino tradesman in his 30s with warm brown skin, short dark hair, a thick black mustache, a navy baseball cap worn forward, a navy work shirt with rolled sleeves, tan work pants, chunky brown work boots and a brown leather tool belt with a red-handled screwdriver.
- Radar: a round, chubby blue clay creature (blue #4664d6) with big white googly eyes and black pupils, dark brows, rosy coral cheeks, a happy open mouth, stubby blue arms and legs with round feet, and a thin grey antenna topped with a coral-orange (#e2553a) ball. Radar carries a cream-white retro telephone handset with a short coiled cord, in its hand or hanging at its side.
- Tally: a living clipboard, a small light-wood clipboard with a blue (#4664d6) metal clip on top worn like a hat, blank white papers clipped on as its body, a small smiling face with bead eyes and rosy cheeks on the top paper, thin blue clay arms and legs, holding a yellow pencil.

## Internal links (every new post)

The weekly task must follow these when it writes a post:

1. **In the body** (not only the closing CTA), link with descriptive anchor text, never "click here" or "here":
   - the matching industry page: `/home-services` (plumbing, HVAC, electrical, roofing and other trades), `/cleaning-services`, `/landscaping` or `/property-management`;
   - the product that fits: `/radar` or `https://taskline.solvrlabs.com` (`target="_blank" rel="noopener"`);
   - `/assessment`.
   Use `class="text-brand-600 hover:text-brand-700 font-medium"`.
2. **Link back from 2 older related posts.** In the two most related existing posts (same industry page first), add one sentence that links the new post by its title. Put it at the end of a section that fits, not inside a story or right before a list. Change nothing else in those posts.
3. **Guides blocks.** `/radar`, `/home-services`, `/cleaning-services`, `/landscaping` and `/property-management` each have a `<!-- Guides -->` section with exactly 3 post cards. If the new post fits a page's topic better than one of its cards, replace that card with one for the new post (copy an existing card's markup; header image: the same 16:9 card image markup as the post's `blog.html` card (`<slug>-1280.webp` srcset), or `/blog/images/<slug>.png` for a fallback header; tag, title and summary from the new `blog.html` card). Always keep 3.

## Recharge posts

Posts under `/recharge/blog` don't use clay scenes. Their header is real app screens in iPhone frames plus one clay character from the Recharge cast (Richie, Swipey, Chatty, Sparky), built by `scripts/recharge-headers/compose.py`:

1. Make one transparent clay cut-out of a cast member (ElevenLabs, same flow and the same one-generation rule as above), upscale it with Real-ESRGAN x4plus at its native 4x (`-s 2` garbles x4plus output into tiles), Lanczos down to 2x, and trim the transparent edges.
2. Pick 2 or 3 iphone18pro screens from the Recharge render library (`~/Documents/social-battery/marketing/renders/`). Use the original RGBA PNGs, real screens only: `scripts/recharge-headers/iphone.py` grows the iPhone 18 Pro frame (black border, aluminium edge, side buttons) outward from each render's own screen alpha, so the corners stay even. The screen already has the Dynamic Island. compose.py calls it for you; for a single framed phone run `python3 scripts/recharge-headers/iphone.py <render.png> <screen width> <out.png>`.
3. Add an entry to `scripts/recharge-headers/spec-clay.json` (backdrop, phones, clay) and run `CLAY_DIR=<cut-outs> python3 scripts/recharge-headers/compose.py scripts/recharge-headers/spec-clay.json <screens dir> <out> <slug>`. Copy `<out>/<slug>.png` (1200x630) to `recharge/blog/images/`.
4. Alt text names the screens and the character, e.g. "Three Recharge screens ... in iPhone frames, with Swipey ...".
5. Check it at full size: every phone must read as a real iPhone (island, side buttons, even corners) and the clay must be clean, with no tiling.
