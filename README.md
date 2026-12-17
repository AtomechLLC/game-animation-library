# Game Animation Library

*learn from the legends of combat design*

[![Action Atlas scrolling through its game animation clips](shared/preview/site-preview.webp)](https://gameanimationlibrary.com)

A catalogue of 338 video game animations across 21 categories (combat and non-combat), each with a description, tags, example games, web references and GIF examples. `template.html` renders it as a browsable page (the "atlas").

## Running a local server

You can run the site locally in two ways. Run either one from the repo root; both serve Action Atlas, Move Explorer
and Trends, and build Action Atlas from `template.html` + `library.json` on each request, so no build step is needed.

| | Python: local review | Node.js: community server |
|---|---|---|
| Start | `python serve_local.py`, or double-click `serve_local.bat` on Windows | `npm start` (same as `node server.js`) |
| Needs | Python 3 | Node.js 20+, no `npm install` needed |
| Opens at | http://localhost:8765 (your browser opens by itself) | http://127.0.0.1:3000 |
| Other port | `python serve_local.py 9000` | `PORT=9000` in `.env` |
| Settings | None | None to start; `.env` for `/admin` (see [DEPLOY-XCLOUD.md](DEPLOY-XCLOUD.md)) |
| Use it to | Mark bad GIFs for Claude to replace ([Local review](#local-review-mark-bad-gifs-with-)) | Try votes, suggestions and the `/admin` review page ([Community features](#community-features-xcloud--any-nodejs-host)) |
| Action Atlas adds | **✕ Bad GIF**, **✕ Needs better GIFs** | ▲/▼ votes, suggest a GIF, propose an animation; **⚑ Mark for replacement** when signed in |
| Saves to | `marks.json` in the repo (commit it so Claude can read it) | `~/library-data/db.json`, outside the repo |

To only look at the pages, either one works. Both can mark a GIF for replacement, but each keeps its marks in its own
store: a leftover from when the community backend was PHP. Merging the two is proposed in
[WP-38](docs/tasks/local-servers-2026-11/wp-38-one-local-server.md).

## Rebuilding

```bash
python build_index.py taxonomy.txt index.json
python merge.py
```

`merge.py` writes `library.json`, `atlas.html` and `todo.json`. `index.json`, `atlas.html` and `todo.json` are generated, so they are ignored by git.

## GitHub Pages

On every push to `main`, `.github/workflows/static.yml` runs `python3 build_page.py action-atlas.html` (template.html + library.json) and publishes the repo root, so the site always matches the committed `library.json`. Run `python build_page.py` locally to preview `action-atlas.html`.

For search engines, the public address is `https://gameanimationlibrary.com` (the `server.js` deployment). Each app
page carries a `<link rel="canonical">` to its page there, also on the GitHub Pages copy, so Google indexes one address.
The redirect pages (`index.html`, `frame-data.html`) point their canonical at the app they open, and `sitemap.xml` lists
only the three app pages. `server.js` serves `sitemap.xml` and `robots.txt` and forwards `www.` to the bare domain
(`SITE_HOST`). The workflow leaves `template.html` out of the GitHub Pages site. When you add an app, add it to
`sitemap.xml` and give it a canonical.

`node tools/perf/baseline.mjs` measures the published site (page loads, interactions, the 3D viewer's idle cost,
memory, deployment size) in an installed Chrome and writes a JSON file; `--base` points it at another copy and
`--only` picks scenarios. The baseline and how to read it are in `docs/reports/performance-2026-10/baseline.md`.

The attack tell and enemy status HUD clips are from [UI Patterns](https://mumedko.wixsite.com/uipatterns/attack-tells) by Ostap Dovbush; each clip names him and links to his page.

The app switcher icons (Atlas, High kick and Histogram) are by Delapouite from [game-icons.net](https://game-icons.net/), under [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/); each app's footer credits them.

### Site preview image

`shared/preview/site-preview.webp` (the animated scroll at the top of this README) and `site-preview.jpg` (its first
frame, 1200×630) show Action Atlas scrolling through its clips. Every app page and `index.html` name the JPG as
`og:image`, because LinkedIn and most other platforms show only a still in link previews. To remake both after the
page changes, run `node tools/site_preview/capture.js` (Playwright and ffmpeg with libwebp; pass another URL to record a
local server). `server.js` serves `shared/` JPG and WebP files for them.

## Move Explorer

The site has three apps, switched from the header, each at a URL named after it: **Action Atlas**
(`action-atlas.html`), **Move Explorer** (`move-explorer.html`) and **Trends** (`trends.html`). The site root
(`index.html`) opens Action Atlas, and Move Explorer's old address (`frame-data.html`, still used by library entries and
shared links) forwards to `move-explorer.html` with the link's game and move. Both are small redirect pages, and
`server.js` and `serve_local.py` redirect the same paths.

`layout-spike.html` (**Previewer** in the app bar) is a layout experiment: Move Explorer's data and viewers in three
panels (a collapsible A–Z game catalogue, every weapon class as an icon tile over the viewer, and an info panel of collapsible sections), for
comparison before any change to the main layout.
The Previewer tab is hidden for visitors in Austria: `shared/appbar.js` hides it when the browser's time zone is
Vienna, or when the site server's `/geo.json` says the visitor's IP is Austrian. The server checks the IP against
`lib/geo-at.json`, RIPE NCC's Austrian address delegations; refresh it with `python3 tools/geo/build_at_ranges.py`.
GitHub Pages has no `/geo.json`, so only the time zone check applies there. The page's own address still opens.

Move Explorer has per-move frame data (startup, active, recovery, cancels, hyper armor, damage), starting
with Elden Ring: browse by weapon class and weapon (icon index), then by move type, or sort and filter every class at once.
It is a static page that loads `frame-data/games.json` and one JSON file per game, so it works on GitHub Pages, `server.js`
(`/move-explorer`) and `serve_local.py` alike. Data format, sources and rebuild steps: [frame-data/README.md](frame-data/README.md).

## Trends

`trends.html` compares the games in Move Explorer: a typical basic attack phase by phase, the spread of startup,
active, recovery and total frames, light vs heavy attacks, cancel windows, i-frames, hyper armor and multi-hits, advantage
on block (fighting games) and a short write-up per game, plus a table of which fields each game's data covers. It reads
the same `frame-data/games.json` and per-game files, so a newly added game shows up on its own; which of its moves count
as basic and heavy attacks (and its write-up) go in `PROFILES` at the top of the page's script. Timings are converted to
60 fps frames (Elden Ring's 30 fps frames are doubled).

## Source data

See the [classification architecture (Markdown + Mermaid)](docs/architectgure/architecture.md) for the current data relationships, Combat/Non-combat rules, Mobility cross-listing, filtering and build flow. Update that document in the same change whenever the documented structure, behavior or data facts change; contributor instructions are in [AGENTS.md](AGENTS.md) and [CLAUDE.md](CLAUDE.md).

- `taxonomy.txt` — the hand-written index. One `# CAT id | Name | description` line per category, then one line per animation: `Name | Subcategory | tags,comma,separated | Game;Game;Game | Description`. An optional sixth field lists other category ids the animation also appears under (written to `also`), so Mobility & Movement can gather the dashes, wall runs and grapples that live in Combat Locomotion, Defense, Exploration and Magic without duplicating them.
- `build_index.py taxonomy.txt index.json` — turns the taxonomy into JSON (ids are `category.slug`).
- `library.json` — the full library: categories plus animations with `references` (title, url, source, game, note) gathered by web search.
- `merge.py` — run in a folder holding `index.json`, `refs*.json` and `template.html`; merges reference files and writes `library.json`, `atlas.html` and `todo.json` (animations still missing references).
- `gifs` field on each animation — GIF examples found on Tenor/Giphy: `page_url` (always), `media_url` (direct file, only when the search page exposed it), `title`, `game`, `host`. Picked from Tenor descriptions, not watched; spot-check before relying on one. Files saved at `gifs/<id>-<n>.gif|webp|mp4` get a `local` path and play inline on the page.
- `missing-references.json` — animations still without web references.
- `template.html` — the library page; `__DATA__` is replaced with library.json.
- `shared/ruler.css`, `shared/ruler.js` — the timeline ruler under the header of Action Atlas, Move Explorer and Trends (keys, playhead, dragging, Left/Right while the ruler has focus). Change the ruler here, not in an app, and bump the `?v=` on the three pages' links.
- `shared/appbar.css`, `shared/appbar.js` — the app bar at the top of all three apps (Funsmith club link, title, app switcher) and its phone layout. Each page writes it with `<script src="shared/appbar.js?v=1" data-app="…">` inside `<div class="approw">`; where the browser supports it, the bar holds still while switching apps (a cross-document view transition). Change the bar here, and bump the `?v=` on the three pages' links.

To add animations: append lines to taxonomy.txt, rebuild index.json, rerun merge.py, republish the page.

- `gifs/` — downloaded copies (Tenor's 200px animated WebP, Giphy's 200w WebP), one per GIF that could be fetched. `local` is the path, `source_url` the file it came from. Tenor links whose page id is 18-20 digits map straight to a media URL; older 7-8 digit ids could not be resolved, so those links stay page-only.
- `add_uipatterns.py` — adds 16 HUD clips from Ostap Dovbush's [UI Patterns: Attack Tells](https://mumedko.wixsite.com/uipatterns/attack-tells) (The Division 2, Star Wars Jedi: Fallen Order, Borderlands 3). It creates three Combat UI entries (Enemy Attack Tell, Enemy Armor Bar & Break, Enemy Status & Intent Icons, also in `taxonomy.txt`), adds a headshot clip to Kill Feed / Kill Confirmation, and cites the page on those entries and the two enemy telegraph entries. Clips are 400px WebP at `gifs/<id>-dov-<n>.webp`, credited as host `UI Patterns by Ostap Dovbush`; rerunning skips clips already present and blocked ones.
- `add_ufd.py` — adds Super Smash Bros. Ultimate hitbox GIFs from [Ultimate Frame Data](https://ultimateframedata.com) to 68 entries (133 GIFs: melee, magic, ranged, defense, fighting, enemies, exploration, interaction, sports and more), saved as 400px WebP at `gifs/<id>-ufd-<n>.webp` (host `Ultimate Frame Data`). The mapping is in the script: `MAP` by GIF name, `MOVES` by frame data move id and clip (run `tools/frame_data/import_ufd_ssbu.py` first); rerunning skips GIFs already present.

## Street Fighter III: 3rd Strike (Baston)

[Baston](http://ensabahnur.free.fr/BastonNew/) by ensabahnur is a 3rd Strike frame data site with hitboxes and a
sprite capture of every frame, extracted from the CPS3 emulator FBA-RR. Two scripts bring it in:

- `python tools/frame_data/import_baston_sf3.py` writes `frame-data/street-fighter-3-third-strike.json` (all 20
  characters, 1,303 moves) and the animated stance icons in `frame-data/icons/street-fighter-3-third-strike/`, for the
  Move Explorer. Downloads are cached in `.cache/baston/`.
- `python tools/frame_data/export_baston_sprites.py` (after the importer) packs every move's frame captures and boxes into
  `frame-data/sprites/street-fighter-3-third-strike/` (~50 MB) for the hitbox preview docked above the 3rd Strike move
  table (`frame-data/sprites2d.js`, in place of the 3D preview).
- `python add_baston.py` (after the importer) renders mapped moves from those frame captures, with Baston's hurtboxes
  and attack boxes drawn on, to `gifs/<id>-baston-<n>.webp` (60 fps, host `Baston`) and adds them to `library.json`
  and to `added` in `gif-screening.json`. The move-to-entry mapping is `MAP` in the script.

Sprites are Capcom's; every clip and move links back to its Baston hitbox viewer.

## Super Smash Bros. Ultimate (Ultimate Frame Data)

[Ultimate Frame Data](https://ultimateframedata.com/smash) by MetalMusicMan (with Zeckemyro and the contributors
credited on the site) has every character's moves with frame data and hitbox GIFs captured from the game.

- `python tools/frame_data/import_ufd_ssbu.py --clips` writes `frame-data/super-smash-bros-ultimate.json` (all 89
  characters, 3,589 moves), the character icons in `frame-data/icons/super-smash-bros-ultimate/` and each move's hitbox
  GIFs as small animated WebPs in `frame-data/clips/super-smash-bros-ultimate/`, which Move Explorer's docked
  previewer steps through frame by frame. One request a second, cached in `.cache/ufd/`.
- `add_ufd.py` (above) puts some of the same GIFs into library entries.

The footage is Nintendo's and the hitbox GIFs are Ultimate Frame Data's; every move and clip links back to the site.

## Elden Ring and No Rest for the Wicked renders

`tools/er_gifs/` renders Elden Ring animations with Move Explorer's 3D preview to animated WebP for library
entries. `jobs.json` maps an entry to a class and move id (or several ids played in a row); `node tools/er_gifs/render.js`
(Playwright + ffmpeg) loads `render.html`, which runs `frame-data/viewer3d.js` paused, seeks it frame by frame, reads each
frame off the canvas, crops to the character over the whole job and writes `gifs/<entry>-er<n>.webp` (360 px, 15 fps).
Then `python tools/er_gifs/add_to_library.py` adds each render to its entry (and any `also` entries) with host
`Elden Ring render`, and to `added` in `gif-screening.json`.

Weapon moves come from the weapon classes. Rolls, backsteps, locomotion, hit reactions, guard, deaths, object actions and
gestures come from the `Common` class: `python tools/frame_data/export_er_common.py "<install>"` bakes the ids listed in
`tools/er_gifs/common_anims.json` (each with a label and what it was wanted for) into the same `anim/` folder.
`render.js --sheet DIR [id or want ...]` draws 8-frame contact sheets of those ids, which is how the ids in `jobs.json`
were picked. Clips the game shows against props (ladder, door, item) are rendered without the prop.

No Rest for the Wicked works the same way (`"game": "no-rest-for-the-wicked"` on a job, 60 fps clips rendered at 15 fps):
`tools/frame_data/export_nrftw_common.py` bakes the player's own non-attack clips (quicksteps, rolls, crouch, swim,
mantles, ladder and wall climbing, wall shimmy) listed in `tools/er_gifs/nrftw_common_anims.json` into its `Common`
class, and `GAME=no-rest-for-the-wicked render.js --sheet` draws their contact sheets.

`render.js --clips no-rest-for-the-wicked` renders every No Rest for the Wicked move, frame by frame with hitboxes on,
to `frame-data/clips/no-rest-for-the-wicked/`. Move Explorer plays those clips instead of the live 3D viewer while
`games.json` gives the game `"preview": "clips"`; remove that line to switch back to the 3D models (see
[Pre-rendered clips](frame-data/README.md#pre-rendered-clips)).

Devil May Cry 3 jobs (`"game": "devil-may-cry-3"`, out `<entry>-dmc<n>`) play Dante's frame data moves by class and move
id (`ebony-ivory` / `ebony-ivory.rain-storm`); `add_to_library.py` links them to the move in Move Explorer.

Where a render now shows a move that an entry only had a weak clip for (flagged for review as a meme, trailer or
unclear shot), the weak clip was taken out: it moved to the entry's `rejected_gifs` and to `removed` in
`gif-screening.json` with the verdict `replaced`, and went on `gif-blocklist.json` so it is not fetched again.

## Removed GIFs (blocklist)

`gif-blocklist.json` lists GIFs removed for good on the review page: their `page_url`, `media_url`, `source_url` and the
SHA-256 of the file. Refresh it from the site with **Export blocklist** on /admin (or
`python blocklist.py --from https://YOUR-SITE/api?action=blocklist`), then run `python blocklist.py`: it moves every
matching GIF in `library.json` to `rejected_gifs` (verdict `blocklisted`) and deletes its file from `gifs/`.
Any pass that adds GIFs must skip candidates on the list: `from blocklist import load, blocked` and drop a candidate
when `blocked(load(), gif, file_bytes)` is true. The site reads `gif-blocklist.json` too.

## Clip screening

`gif-screening.json` records a frame-by-frame check of every downloaded clip for memes, reaction edits, TV/anime/real-life footage and clips that don't show the named move. Clips flagged at medium or high confidence were deleted from `gifs/` and moved to the animation's `rejected_gifs` list (with a `screened` note) so the page no longer shows them. Low-confidence or unclear calls stay in `gifs` with a `screened` note for a human to check. `needs_replacement` lists animations left with no screened local clip.

Clips added later to fill empty or single-clip entries are listed under `added` in `gif-screening.json` and carry a `screened` note with verdict `added`; confidence `low` marks a weaker match worth a second look.

## Community features (xCloud / any Node.js host)

`server.js` (Node.js 20+, no dependencies) serves the atlas with voting (▲/▼ on every GIF), "Suggest a replacement" /
"Suggest a GIF" (link or file upload of a GIF, WebP, MP4, MOV or WebM, capped at 4 MB, 8 s and 1920 px; GIFs and videos
are converted to an animated WebP with ffmpeg, which the app downloads if needed), and an owner
review page at `/admin`. Submitted GIFs (uploads and links) are
stored on the site and stay hidden until approved; an approved replacement takes the original GIF's place on the page.
GIFs that collect enough downvotes are flagged and queued for a Giphy/Tenor replacement search; candidates wait for
review like community suggestions.
Visitors can also **propose a new animation** the library is missing (name, category or a new one, description, games,
an example link and an optional clip). Proposals stay private; on `/admin` you edit, approve or reject them, and
**Export approved proposals** gives `taxonomy.txt` lines to paste in before running `build_index.py` and `merge.py`.
On the static GitHub Pages copy the same form opens a prefilled GitHub issue.
Setup: [DEPLOY-XCLOUD.md](DEPLOY-XCLOUD.md). Code: `server.js`, `lib/*.js`, `.env.example`.

## Local review: mark bad GIFs with ✕

On Windows, double-click `serve_local.bat` (or run `python serve_local.py`). Your browser opens http://localhost:8765; keep the console window open while you review.

- Open an entry and press **✕ Bad GIF** under any clip you want replaced, or **✕ Needs better GIFs** for the whole entry. Press again to unmark.
- Cards with marks show a red ✕; the **Only entries marked bad ✕** filter lists them.
- Marks are saved instantly to `marks.json` in this folder (entry id and name, GIF key, page URL, local file, title, time).

To get replacements, ask Claude to "search for better GIFs for my marks". Claude reads `marks.json` from this folder on your computer or from the repo (commit and push it), finds candidates for each marked entry, and clears the marks it has handled.
Replacement clips are saved as `gifs/<id>-r<n>.webp` (Tenor 200px WebP); the clips they replace move to `rejected_gifs` with a `screened` note and are listed under `removed` in `gif-screening.json`.

## Design skill (Impeccable)

`.claude/` carries [Impeccable](https://github.com/pbakaus/impeccable) (Apache 2.0), a frontend design skill for Claude Code: `/impeccable critique`, `audit`, `distill`, `polish`, `shape` and more, plus hooks in `.claude/settings.json` that run its design detector after Claude edits UI files. The launcher downloads its engine into `~/.impeccable/bin/` on first run and checks it against `engine-checksums.txt`; the engine binaries are git-ignored. You can also scan a page yourself with `.claude/skills/impeccable/scripts/impeccable detect template.html`. To update, run `npx impeccable update` from the repo root and commit the result; to turn off its anonymous usage data, run `impeccable telemetry off` or set `IMPECCABLE_NO_TELEMETRY=1`.
