# Meat & Potatoes — how this site actually works

Last updated: August 2026

---

## Where things live

```
/                                  ← repo root (not served)
├── README.md                      ← this file
├── assets/                        ← originals, not served
└── site/                          ← THIS FOLDER IS THE WEBSITE
    ├── index.html                 ← homepage
    ├── what.html  why.html  how.html
    ├── where.html who.html  cookbook.html
    ├── <one .html per article>    ← 32 of them
    ├── support.js                 ← page renderer (generated — do not edit)
    ├── image-slot.js              ← image helper (generated — do not edit)
    ├── mp.css                     ← OUR shared styles (safe to edit)
    ├── mp.js                      ← OUR shared behaviour (safe to edit)
    └── assets/
        ├── kitchen-hero-web.jpg   ← homepage hero
        └── og-default.jpg         ← 1200×630 social preview image
```

**Cloudflare Pages must have its build output directory set to `site`.**
Everything outside `site/` is source material and is not published.

---

## How the pages render — read this before editing anything

These pages are **React apps**, not plain HTML.

`support.js` downloads React and ReactDOM from `unpkg.com` when the page
loads, then renders the content inside the `<x-dc>` element. Consequences
worth knowing:

- **Nothing renders if JavaScript is off or unpkg.com is unreachable.**
  A visitor behind a firewall that blocks CDNs sees a blank page.
- **Link previews still work.** Social crawlers read the `<meta>` tags in
  `<head>`, which are static, so LinkedIn and similar are unaffected.
- Hand-editing the markup inside `<x-dc>` works, but it is generated
  output — regenerating a page from Claude Design overwrites your edits.

*Improvement worth making later:* download React and ReactDOM into
`site/assets/` and point `support.js` at the local copies. That removes a
third-party dependency from every page load. Not urgent, but it is the
biggest fragility in the site.

---

## The email signup

Written **once**, in `mp.js`. It is not pasted into any HTML file.

Every page loads:

```html
<link rel="stylesheet" href="./mp.css">
<script src="./mp.js" defer></script>
```

`mp.js` then puts the signup block at the bottom of any page that has an
`<article>` element — which is every article, automatically. New articles
get it with no extra work.

| To change | Edit |
|---|---|
| The wording | `COPY` block near the top of `mp.js` |
| The colours, spacing, layout | `.mp-subscribe` rules in `mp.css` |
| Which Kit form it feeds | `KIT` block at the top of `mp.js` |

To put the signup somewhere that isn't an article — the cookbook, say —
drop this anywhere in that page's body:

```html
<div data-mp-subscribe-here></div>
```

The form goes there instead. One per page; the script will not duplicate it.

### Current Kit form
- Form ID `9821730`, UID `6fd02b8332`
- Confirmation (double opt-in) is on
- Spam protection is **off** — turn on reCAPTCHA in Kit's form settings if
  junk signups appear

---

## Publishing a new article

There is no template system. Each article is a complete, standalone HTML
file. Three steps:

**1. Add the file.** Put `your-slug.html` in `site/`. Copy an existing
article as a starting point.

**2. Check the `<head>`.** It needs, at minimum:

```html
<title>Your headline — Meat &amp; Potatoes</title>
<meta name="description" content="One or two complete sentences. Do not leave it cut off mid-word.">
<meta property="og:title" content="Your headline — Meat &amp; Potatoes">
<meta property="og:description" content="Same as the description.">
<meta property="og:type" content="article">
<meta property="og:url" content="https://meatandpotatoes.ai/your-slug">
<meta property="og:image" content="https://meatandpotatoes.ai/assets/og-default.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:site_name" content="Meat &amp; Potatoes">
<meta name="twitter:card" content="summary_large_image">
<link rel="canonical" href="https://meatandpotatoes.ai/your-slug">
<script src="./support.js"></script>
<link rel="stylesheet" href="./mp.css">
<script src="./mp.js" defer></script>
```

Swap in a custom `og:image` when you have one. Skipping these means the
piece shows up on LinkedIn as a grey box.

**3. Add it to the cookbook.** This is the step that gets forgotten.
The article cards in `cookbook.html` are plain HTML, newest first. Find
`id="cb-grid"`, copy the first `<a ... class="... cb-card" ...>` block,
paste the copy above it, and change five things:

- `href="your-slug.html"`
- `data-cat="AI"` (one of AI, Blockchain, Web3, NFTs, Metaverse; this is
  what the topic filter reads)
- the category label, the headline and the one or two sentence excerpt
- the date and read time line, for example `NOV 2026 · 12 MIN`

The "37 pieces" count updates itself, and so do the three "Fresh from
the cookbook" cards on the homepage: they show the first three cards in
this grid (skipping Start here), so keep the newest article at the top. Also add the page to the `ItemList`
near the top of the file and to `sitemap.xml`.

**An article with no card in the cookbook is invisible.** There is nothing
that checks this for you.

Homepage cards are separate again, in `index.html`. Update those by hand if
the piece should be featured.

---

## Known issues

- **Eight legacy Web3 articles have meta descriptions that end mid-word**
  with an ellipsis (`crypto-trade-in-the-nft-sweatshirt`, `depin-101`,
  `reframing-the-metaverse`, `the-intersection-of-the-metaverse`,
  `the-true-cost-of-a-sh-tcoin`, `tokenization-reality-check`,
  `what-is-web3`, `why-crypto-can-t-have-a-one-size-fits-all`). They need
  descriptions written by hand.
- **The article list is duplicated** between `cookbook.html` and
  `index.html`. Changing one does not change the other.
- **The nav and footer are copied into all 39 files.** Changing the nav
  means changing 39 files. Worth consolidating if it becomes a chore.
- **`kitchen-hero-web.jpg` has a mouse cursor visible in it** — it was
  captured as a screenshot. Replace with the clean original when possible.
  It also appears in `og-default.jpg`, which is cropped from it.
- **No sitemap.xml and no robots.txt.**

---

## Deploying

Cloudflare Pages watches this repo and rebuilds on push to `main`.

Do the work on a branch. Cloudflare builds a preview URL for every branch,
so you can click through the whole site before it becomes live. Merge to
`main` only after the preview looks right.

Never delete the repo to "start clean." Branch instead — the history is the
only way back if a deploy goes wrong.

---

## November 2026 changes

- **The header and footer are now the same block in every page**, styled
  in `mp.css` (`.mp-nav`, `.mp-dd`, `.mp-footer`). The question-word
  links live in one dropdown, "The basics". To restyle, edit `mp.css`.
  To change the links, the markup has to change in every HTML file, so
  regenerate it with a script rather than by hand.
- **`who.html`, `work-with-us.html`, `how.html` and `assertion-lens.html`
  are plain HTML.** They do not load `support.js`, so they render with
  JavaScript off and do not depend on unpkg.com.
- **`who.html` is the people page.** The AI cast page that used to live
  there is now `whats-inside.html`.
- **Prompts get one page each** (`assertion-lens.html` is the first), with
  a copy button driven by `data-mp-copy` in `mp.js`.
- `sitemap.xml` and `robots.txt` exist now; add new pages to the sitemap.
- **All articles are now plain HTML** (12 November). No page loads `support.js`
  any more (16 November). `support.js` and `image-slot.js` are unused and
  can be deleted once the branch has been live for a while.
- **`where.html`: the country cards are the data.** The globe reads each
  country's posture, law and notes from the cards in the "Country by
  country" section. To change a country, edit its card; `data-stance` is
  0 to 100, higher means leaning in. The globe library and the country
  outlines are in `assets/vendor/`, so the page no longer depends on
  unpkg.com.
- **`what.html`: the nine definitions are `<details>` blocks**, so they
  open and close without any script.
- **Do not use an `<article>` tag for anything that is not an article.**
  `mp.js` puts the email signup inside the first `<article>` on a page.
- **`aria-assessment.html` is a self-contained tool.** Its styles and
  script are in the page. Answers are kept in the visitor's browser
  (localStorage key `mp.aria.v1`); nothing is sent anywhere.
- **The header's "Work with us" button is a `mailto:` link** to
  hello@meatandpotatoes.ai. The offers page is still `work-with-us.html`,
  linked as "Services" in the header and footer, and from the homepage and About.

## December 2026: search and feed changes

- **Page titles** (`<title>`) are now written for search and kept under about 60 characters. They can differ from the headline on the page. When you add an article, write the title as the question a reader would type.
- **Descriptions** are kept between 70 and 165 characters.
- **RSS feed:** `site/feed.xml` is built from the cards in `cookbook.html`. After adding an article card, run `python3 tools/build_feed.py` from the repo root.
- **Read next:** every article ends with a `<nav class="mp-next">` block of three related links (styled in `mp.css`). Add one by hand to a new article, inside `<article>` at the very end.
- **Homepage photo:** served as WebP in three sizes (`assets/kitchen-hero-960/1280/1760.webp`), with the original JPEG as the fallback.
- Every page now carries structured data (`application/ld+json`).

## December 2026: share images, share buttons, AI terms

- **Share images:** every page has its own 1200x630 card in `site/assets/og/<page>.jpg`, referenced by its `og:image` tag. `tools/build_share_images.py` shows how they were made (it needs Playwright, Chrome and the three fonts installed locally; paths at the top of the file need adjusting). The homepage and "Could AI actually kill you?" keep their own images.
- **Share buttons:** `<div class="mp-share">` holds LinkedIn, X, email and copy-link. Articles carry one above "Read next"; each verdict on the short-version page carries a small one. The copy button uses `data-mp-copylink="https://..."` (handled in `mp.js`).
- **AI terms:** ten pages (`what-is-*.html`, `why-does-ai-make-things-up.html`) plus the index `ai-terms.html`. They are linked from the header menu, the footer, `whats-inside.html` and `faq.html`, and listed in the sitemap.
