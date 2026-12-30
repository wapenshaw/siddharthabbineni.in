# wapenshaw.dev

An armoury with one weapon for each app: a static page made with [Astro](https://docs.astro.build) and served by Cloudflare as a static-assets Worker. It shares nothing with the portfolio and the blog, which are Next.js on Azure.

```sh
cd apps/wapenshaw
npm ci
npm run dev        # shows changes as you save them, at http://localhost:4321/
npm run preview    # the finished page with its security headers, at http://127.0.0.1:4174/
```

| To change                                     | Edit                              |
| --------------------------------------------- | --------------------------------- |
| An app's text, links or place in the hall     | `src/data/apps.ts`                |
| The introduction                              | `src/components/Hall.astro`       |
| Search engine and link-preview text           | `src/components/SearchTags.astro` |
| The look, and where things sit on the picture | `src/styles/site.css`             |

## Deploy

`.github/workflows/deploy-wapenshaw.yml` builds and deploys the page when a change to `apps/wapenshaw/` reaches `master`. To run it by hand: `gh workflow run deploy-wapenshaw.yml`.

It needs two repository secrets: `CLOUDFLARE_API_TOKEN`, from Cloudflare's "Edit Cloudflare Workers" template and limited to this account and the zone `wapenshaw.dev`, and `CLOUDFLARE_ACCOUNT_ID`. To deploy from your own computer, put them in the environment and run `npm run deploy`. To go back to an earlier version, run `npx wrangler rollback`, then revert the change on `master` too.

The apps' own pages are not here. Each is in its app's repository, which deploys it.

## How it works

- Each weapon is a link to its section (`#farpane`), so the page works without JavaScript and the browser's Back button works. `src/scripts/hall.js` adds the walk up to a weapon, turning it by hand, the keys (left, right, Escape) and the fire. With reduced motion, nothing moves by itself.
- The hall is one picture, 3200 × 1624. Names, fire and lit weapons are placed on it in percent, in `src/styles/site.css`.
- The Content-Security-Policy in `public/_headers` allows no inline styles or scripts, and the build stops if a page has one. It allows Cloudflare Web Analytics, whose script Cloudflare adds to the page.

## The pictures

The hall is a 3D scene, rendered to pictures. `art/scene.py` is the whole scene: it builds the hall and the weapons in Blender's Python package and renders them. `art/windows/` has the pictures of the apps.

```sh
sh art/render.sh                 # everything
sh art/render.sh setup           # Blender's package into .venv/, the textures into art/tex/
sh art/render.sh hall            # the hall, and each weapon lit up
sh art/render.sh turn nuprint    # one weapon's 72 views, 5 degrees apart
sh art/render.sh pictures        # art/renders/ into src/assets/
```

It needs uv, FFmpeg and an NVIDIA RTX card. On Windows, run it in Git Bash.

Git ignores `art/tex/` (68 MB), `art/renders/` (90 MB) and `.venv/`. `render.sh` makes all three again. The textures are stone, wood and leather from Poly Haven, CC0.

### Adding an app

1. In `art/scene.py`, write its weapon as a function, add it to `WEAPONS` and give it a place in `X`. The plinth, name plates, rack and posts are sized for three weapons, so widen them too.
2. In `art/render.sh`, add its `hover` line, and its name to the `turn` loop. Add its name to both loops in `art/pictures.sh`, and a picture of the app to `art/windows/`.
3. Render everything. The `hall` step prints where the names, fire and lit weapons go in `src/styles/site.css`.
4. Add the app to `src/data/apps.ts`, and to the descriptions in `src/components/SearchTags.astro`.
5. Take `public/og.jpg`, the link preview, again: a 1200 × 630 screenshot of the page.
