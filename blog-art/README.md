# blog-art

Blog header images for solvrlabs.com, drawn in code with the **animate** skill (github.com/cth9191/animate) in the **solvr-flow** style.

- `styles/solvr-flow/` — the style: `kit.js` (drawing code), `STYLE.md` (palette, topic treatments, frame checklist), `sample.png`.
- `pieces/blog-headers/` — the header "piece": one function per header in `src/scenes.js`, listed in `HEADERS` in `src/head.html`. Each header is a 1s era; render era *i* at t = i + 0.5.
- Finished images go to `blog/images/<slug>.png` (1200x630, used for the blog card and the link preview).

## Make a header by hand

Needs Node 18+, Playwright with Chromium, ffmpeg, and DM Sans installed as a local font.

```bash
SKILL=<path to the animate skill>          # e.g. ~/.claude/plugins/.../animate/skills/animate
node $SKILL/tools/build.mjs blog-art/pieces/blog-headers
node $SKILL/tools/still.mjs blog-art/pieces/blog-headers 0.5 blog/images/<slug>.png
```

## Weekly automation

A Claude scheduled task runs every Monday morning: it takes the next topic from `blog/topics.json`, writes the post in the site's format, draws its header with the topic's treatment, adds the card to `blog.html`, and leaves the changes in this folder for review. Push them when you're happy.

## Internal links (every new post)

The weekly task must follow these when it writes a post:

1. **In the body** (not only the closing CTA), link with descriptive anchor text, never "click here" or "here":
   - the matching industry page: `/home-services` (plumbing, HVAC, electrical, roofing and other trades), `/cleaning-services`, `/landscaping` or `/property-management`;
   - the product that fits: `/radar` or `https://taskline.solvrlabs.com` (`target="_blank" rel="noopener"`);
   - `/assessment`.
   Use `class="text-brand-600 hover:text-brand-700 font-medium"`.
2. **Link back from 2 older related posts.** In the two most related existing posts (same industry page first), add one sentence that links the new post by its title. Put it at the end of a section that fits, not inside a story or right before a list. Change nothing else in those posts.
3. **Guides blocks.** `/radar`, `/home-services`, `/cleaning-services`, `/landscaping` and `/property-management` each have a `<!-- Guides -->` section with exactly 3 post cards. If the new post fits a page's topic better than one of its cards, replace that card with one for the new post (copy an existing card's markup; header image `/blog/images/<slug>.png`, tag, title and summary from the new `blog.html` card). Always keep 3.
