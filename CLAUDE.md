# Kidmat Yafo — company website

Static one-page site for Kidmat Yafo Megurim (קידמת יפו מגורים). Hebrew, right-to-left, one fluid page for desktop and phone.
Sister site of Bilu 10 (repo `bilu10`, live at https://bilu10.com). Main domain: kidmatyafo.co.il (the company's established address; DNS at SPD hosting, pointed to Vercel on 12 Nov 2026). kidmatyafo.com (GoDaddy) is a second address for the same site. Do not touch DNS without Amir.

## Where the design comes from
The design is made in a claude.ai canvas ("קידמת יפו — סקיצת אתר חדש").
- `src/Main.dc.html` — the home page, exported from the canvas desktop board (the page is fluid; there is no separate phone file)
- `assets/` — every image, plus `assets/blobs.json`, which maps canvas image ids (`/_blob/<id>`) to file names
- `build.py` turns these into `dist/` (index.html, img/, sitemap.xml, robots.txt) and adds the page title, description,
  share image, structured data, the contact-form sender and the menu behaviour.

## Rules Amir set
- Don't change texts or structure without asking.
- No "תמ״א 38" wording (use "חיזוק ותוספת"); don't present the company as the executing contractor.
- Contact-form enquiries go to hadadbox@gmail.com (formsubmit.co).
- SEO priority: searching "קידמת יפו" should bring up this site; "בילו 10" should bring up bilu10.com.

## Syncing a canvas change
1. Replace `src/Main.dc.html` with the canvas board file; add any new image to `assets/` and its id to `assets/blobs.json`.
2. Run `python3 build.py` — it must finish without "Missing image".
3. Check `dist/index.html` at 1440 wide and at 390 wide.
4. Commit and push to `main`.

## The Tchernichovsky 10 penthouse landing page
`/penthouse` is an English landing page for the penthouse at Tchernichovsky 10, with its live 3D plan (`/penthouse/3d`) embedded.
Both are prebuilt files in `penthouse/` (`index.html`, `3d.html`); `build.py` only copies the folder into `dist/`. The page uses
`/img/proj-tchernichovsky.jpg`, which the home page already ships. It was added in code, not in the canvas. The pages carry `noindex`
until Amir approves the texts.

## 3D plans: area names start off (Amir, 19 Nov 2026)
Every 3D plan opens with the area names off and the cm figures off; the Areas and cm switches turn them on. Do not ship a 3D page with Areas on by default.

## Inside walk in the penthouse 3D plan (22 Nov 2026)
`penthouse/3d.html` has a full-width 'Walk inside' button under the view buttons: eye-level camera, full-height walls, drag to look, pad / arrow keys / wheel to walk (no collisions). Added to the built page by `tools/walk_patch.py penthouse/3d.html "Walk inside" "Views" -2.6,1.6,-1.0 -3.2,1.55,-1.6`; run it again after a rebuild of the 3D page.

## Penthouse 3D plan: living room and depth pass (18 Dec 2026)
`penthouse/3d.html` was patched in place (no build scripts for this page): a soft corner sofa 75 cm deep against the west window (four seats, `soft:1` in the sofa data) with one side seat square to the south glazing, a wider coffee table, no armchair, the arc lamp at the north end; contact shadows along the walls; arrow keys move the view outside the walk view. The two scripts that did it are `tools/penthouse_living_patch.py IN OUT` (data and engine, asserts every anchor) then `tools/penthouse_floorfix.py IN OUT` (heals the old baked floor shadows in the living zone and bakes the new ones). They were written against the page as it was before this commit and are kept as a record; do not run them again on the patched page.
