# Supreme Music Group — website

Static site. Five pages, no framework, no build step, no dependencies.
Open `index.html` in a browser, or drop the whole folder on any host
(Netlify, Vercel, Cloudflare Pages, GitHub Pages, S3, plain Apache).

```
index.html          Home — hero, card wall, marquee, statement, artist band
who-we-are.html     The label, and how it works
what-we-do.html     Services
artist.html         Swifty Beats
contact.html        One address, routed by subject line
assets/css/site.css Whole design system, ~300 lines
assets/js/site.js   Nav, scroll wipes, cursor. Enhancement only.
assets/img/gen/     AI-generated atmospheric imagery
assets/img/releases/Real cover art
tools/serve.py      Local preview server (no-store headers)
tools/gen_images.py Regenerates assets/img/gen via Vertex AI
tools/check.py      Smoke check — run before every deploy
```

## Preview locally

```bash
python3 tools/serve.py        # http://127.0.0.1:8912
```

Use this rather than `python3 -m http.server`. The plain server lets the
browser heuristically cache CSS, JS and images, so edits appear to have no
effect — and overwriting an image while the server is live can leave a
truncated copy in the browser cache that renders as a blank panel. `serve.py`
sends `no-store` on everything.

## Check before deploying

```bash
python3 tools/check.py
```

Verifies every local `href`/`src` resolves, one `<h1>` per page, nav
current-page markers, `alt` and intrinsic dimensions on every image, and
that the card wall still has its three columns.

## Design system

One typeface — **Archivo**, variable on both `wght` and `wdth`. Display runs
compressed at `wdth 62`, body at `wdth 100`. The width axis is what separates
the two voices, not a second family.

**There is no accent colour, deliberately.** Every colour on the page arrives
through photography and artwork. Interaction is expressed as a hard inversion
(dark to light, `steps(2)`), never a tint. If you add a brand colour later,
add it in one place — `:root` in `site.css` — and expect it to fight the
photography.

| Token | Value | Is |
|---|---|---|
| `--lacquer` | `#12090A` | Background. Warm oxblood-black, from a dhol's lacquered shell. Not neutral `#111`. |
| `--lacquer-lift` | `#1C1213` | Raised surfaces, type-only tiles |
| `--rope` | `#3A2C28` | Hairlines and card edges |
| `--bone-dim` | `#8C8178` | Secondary text |
| `--bone` | `#EFE7DA` | Primary text. Goatskin drumhead. |
| `--flash` | `#FFFFFF` | Hover and active only |

## Adding a release

Add one `<a class="tile">` to whichever `.cards__col` is currently shortest in
`index.html`. Aspect ratio comes from the class: `.tile` alone is 4:5,
`.tile--sleeve` is square (an album sleeve's own shape), `.tile--tall` is 3:4.

The wall is **three column elements**, not a grid of rows, and that is
deliberate. In a grid, cards sharing a row share a baseline, so row two cannot
start until the tallest card in row one has finished — the columns would move
in lockstep. Three independent stacks let the middle column's second card begin
while the right column's first is still going, which is the interleaving the
design depends on. `columns: 3` would also flow independently, but the browser
decides how many cards land in each; here we decide.

Columns 2 and 3 are dropped by `margin-top` (21vh and 7vh) to stagger their
starts. Try to keep the three columns ending within roughly 200px of each
other — a column that falls far short leaves a visible hole in the wall.

Cards are deliberately **not** flush. The hero stays pinned behind the whole
wall, so the gaps between cards are where the headline shows through — that is
the effect, not a side effect. Anything that makes the wall opaque edge to edge
(a background on `.cards`, zero gaps) throws it away.

## Adding an artist

Copy `artist.html`. The card wall is keyed on releases, not artists, so a
second artist's records slot into the same wall — put the artist name in
`.tile__meta`. Add the page to the nav in all five files and to `PAGES` in
`tools/check.py`.

## Regenerating imagery

```bash
python3 tools/gen_images.py            # all plates
python3 tools/gen_images.py dhol city  # named plates only
```

Writes PNGs to `assets/img/gen/`. Compress them afterwards — macOS has
`sips` built in:

```bash
sips -s format jpeg -s formatOptions 70 --resampleWidth 2400 x.png --out x.jpg
```

Uses Vertex AI `gemini-3-pro-image`, project from `GOOGLE_CLOUD_PROJECT`,
`location="global"`. Credentials come from the environment; the key is
predict-only.

## The logo

`assets/img/brand/smg-lockup.webp` is the real SMG mark, cut out of the
supplied artwork in `assets/img/brand/smg-logo-source.jpg`. It is **not**
generated, and it should not be.

How it was made, in case it needs redoing at another size:

1. The source is a 749×749 circular badge on pure black. The wide lockup — the
   letters plus the `SUPREMEMUSIC.GROUP` caption — occupies the box
   `(98, 296) → (651, 455)` inside the white ring.
2. The background is removed by **flood-filling from the edges**, not by keying
   on brightness. The glyphs are filled with a night skyline, so plenty of
   their interior pixels are near-black as well; a luminance key punches holes
   straight through the letters. The background is the one black region
   connected to the border, so that is what gets cleared.
3. Brightness +55%, contrast +12%. At 44px tall the untouched skyline averages
   to a dark brown and the mark disappears into the header. This is a
   small-size legibility treatment, not a recolour.
4. Saved as WebP at 120px tall (~2.7× the largest rendered size). PNG was 70 KB
   for the same pixels; WebP is 27 KB, and it loads on every page.

**Gemini was tried for this and rejected.** Asked to reproduce the mark at
higher resolution, it dropped the `SUPREMEMUSIC.GROUP` caption entirely,
returned a white background, and redrew the letterforms — a different logo
wearing the same initials. Image models cannot be trusted to reproduce a
specific set of glyphs, and a brand mark is exactly the case where an
approximation is worthless. Use the source file.

The mark is sized by **height**, never width: the header is a fixed strip and
the lockup's 3.19:1 ratio should decide how wide it gets.

## What is not generated

Cover art for **Let Me Go**, **Freedom** and **Ma Penzi** is the real artwork,
pulled from the artist's own channels. These are released records — generating
artwork for them would put fake sleeves for real songs on the label's site.
The **Asian House Volume 1** card uses a generated texture rather than a
mocked-up sleeve, because the EP has no cover yet. The portrait on
`artist.html` is the real photograph.

`dhol`, `tape` and `crate` sit on the release wall beside real sleeves, so they
take the `COLOUR` look in `tools/gen_images.py` instead of the shared
desaturated `LOOK`. Regenerating them with the default direction would make
them the only monochrome cards in the wall.

Replace the Vol 1 card's background with the real sleeve when it exists.

## Six things not to undo

**`height:auto` in the global `img` rule.** Every `<img>` carries `width` and
`height` attributes to prevent layout shift, and those attributes are
presentational hints for the CSS `width`/`height` properties. Without
`height:auto`, `aspect-ratio` is ignored and covers render as tall strips.
`.tile__img` and `.band__img` opt out by setting `height:100%` themselves.

**The header scrim on `.head::before`.** `backdrop-filter` on `.head` itself
would make it the containing block for `position:fixed` descendants, which
traps the nav panel inside the 55px header strip. Keep the filter on the
pseudo-element.

**`body{overflow-x:clip}` — not `hidden`.** `hidden` makes the body a scroll
container, and `position:sticky` on any descendant then has nothing to stick
to. The home page hero stops pinning and scrolls away. `clip` does the same
job without creating a scroll container.

**`.over > * + * { margin-block-start: -1px }`.** Section boxes land on
fractional pixels (clamp padding, aspect-ratio cards), so the seam between two
of them is a sub-pixel hairline — and the pinned hero sits right behind it,
showing through as a 1px slice of the photo inside `SUPREME`. It reads as a row
of dashes at the section boundary. The overlap closes it.

**`aspect-ratio` on `.tile`.** A tile's photo is `position:absolute`, so it
contributes no height. Without the ratio the card collapses to the height of
its caption and reads as a stray text strip in the column.

**`white-space:nowrap` on `.hero__type`.** The two hero lines are sized to
fill the hero's content box to the pixel, from measured glyph advances. A
sub-pixel drift without `nowrap` breaks `MUSIC GROUP` onto two lines and
wrecks the composition; overflowing by a pixel is invisible.

## Changing the hero headline

The two lines are set in `cqw` (percent of the hero's content box) so each one
fills the width exactly: `.hero__l1` is `100 / 3.477em`, `.hero__l2` is
`100 / 4.992em`, where those ems are the measured advance width of the string
at `"wdth" 62, "wght" 800`. New words mean new numbers. Measure them in the
browser, at the size they will actually render — advances round differently at
100px and at 380px, and a figure taken from a small probe is a couple of
percent out:

```js
const el = document.querySelector('.hero__l1');
const r = document.createRange(); r.selectNodeContents(el);
r.getBoundingClientRect().width / parseFloat(getComputedStyle(el).fontSize)  // → em
```

Then `font-size: min(<100/em>cqw, <that * 1.6>svh)`. The `svh` half only binds
on a short wide window; both lines share the same 1.6 ratio so they always
scale together. Under 620px the second line splits into `.hero__w1` /
`.hero__w2`, each filling on its own — one flush line of `MUSIC GROUP` leaves
a phone screen almost empty.

The photograph behind `SUPREME` is `assets/img/gen/hero.jpg`, generated by
`tools/gen_images.py hero`. It is the one plate with its own art direction
(`LOOKS["hero"]`): the shared look crushes blacks, and a dark image clipped
inside letterforms is an invisible headline. Keep any replacement bright edge
to edge.

## Scroll

Two separate things, both off under `prefers-reduced-motion`:

**Card drift** is a CSS scroll-driven animation (`animation-timeline: view()`).
Each card tracks the scroll at a slightly different rate across its time on
screen, which is what reads as depth. No JS, and it cannot desync from the
scrollbar. Unsupported browsers get static cards.

**Scrolling itself is native.** There is no wheel handler and nothing calls
`preventDefault` on a scroll gesture. An eased "smooth scroll" wheel handler
was tried here and removed: easing toward a target means every gesture keeps
travelling after the fingers stop, which reads as slow and automatic however
fast the easing constant is. A trackpad is already smooth, and native scroll is
the only one that never lags the input.

`html{scroll-behavior:smooth}` stays — it only animates anchor jumps and
`scrollTo()`, never a wheel or trackpad gesture.

If smoothing is ever wanted again, the thing to know is that the usual
implementation transforms a wrapper element, and that would break every
`position:sticky` and `position:fixed` element on the page, including the
pinned hero the home page is built around.

## The contact form

There is no backend: this is five HTML files on a static host. The form on
`contact.html` therefore composes the message and hands it to the visitor's own
mail client via `mailto:`, in ~20 lines at the top of `site.js`.

That is a deliberate choice over the alternative, which is to POST to nothing
and show a success message anyway. A form that says "Message sent" while
binning the message costs the label real enquiries, and nobody finds out for
months. Here the visitor ends up looking at their own outbox, so they can see
whether it went.

Consequences worth knowing:

- The visitor needs a configured mail client. The direct address stays visible
  beside the form for anyone who does not have one, and the status line after
  submit repeats it.
- Nothing is logged or stored anywhere. There is no submissions list.
- Validation is native (`required`, `type="email"`, `type="url"`). The browser
  blocks submit and writes the messages; there is no hand-rolled validator.
- The address appears once, in the form's `action`. The JS reads it from there.

**To use a real endpoint instead** (Formspree, Netlify Forms, Basin — all free
at this volume and none need a design change): set the form's `action` and
`method` in `contact.html`, then delete the `contact form` block in `site.js`.
The markup and styles work unchanged, and `action` doubles as the no-JS
fallback today.

## Before it goes live

- `info@suprememusic.group` is taken from the Instagram bio. Confirm it is monitored.
- `og:image` and `canonical` are absolute on `https://suprememusic.group/`.
  Change them if the domain differs.
- **The contact form has no server** — see below. It hands off to the
  visitor's mail client. Point it at a real endpoint before launch if the
  label would rather receive submissions directly.
- `supreme-music.group` (hyphenated) is an unrelated Vienna classical label
  that currently outranks SMG. Worth a Google Business listing and consistent
  "London / artist management" wording to separate them.
