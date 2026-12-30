# siddharthabbineni.in

The source of my three websites. Each one is its own app, with its own packages.

| Site | Folder | Made with | Hosted on |
| --- | --- | --- | --- |
| [siddharthabbineni.in](https://www.siddharthabbineni.in), my portfolio | `apps/portfolio` | Next.js | Azure Static Web Apps |
| [blog.siddharthabbineni.in](https://blog.siddharthabbineni.in), my blog | `apps/blog` | Next.js, exported as plain files | Azure Static Web Apps |
| [wapenshaw.dev](https://wapenshaw.dev), the apps I make | `apps/wapenshaw` | Astro | Cloudflare Workers |

## Run it

You need Node.js 22.

```sh
npm run setup            # installs the packages for the portfolio and the blog
npm run dev:portfolio    # http://localhost:3000
npm run dev:blog         # http://localhost:3001
```

The portfolio gets its blog posts from the local blog, so run both to see them.

It also runs without any API keys. To see Steam and Xbox achievements on your own computer, put `STEAM_API_KEY`, `STEAM_USER_ID` and `XBOX_API_KEY` in `apps/portfolio/.env.local`, which Git ignores.

wapenshaw.dev has its own [README](apps/wapenshaw/README.md).

## Where things are

| To change | Edit |
| --- | --- |
| Jobs | `apps/portfolio/config/experience.ts` |
| Apps in the Garage | `apps/portfolio/config/quests.ts` |
| Name, tagline and links | `apps/portfolio/config/profile.ts` |
| Resume | `apps/portfolio/public/SA-Resume.tex`; the deploy builds the PDF from it |
| Blog posts | `apps/blog/posts/` |
| Apps on wapenshaw.dev | `apps/wapenshaw/src/data/apps.ts` |

## Release

1. Open a pull request to `master`. Its title is a [Conventional Commit](https://www.conventionalcommits.org), such as `feat(blog): add a post`.
2. Squash-merge it. GitHub Actions then deploys the sites whose folders changed.
3. release-please keeps a pull request open with the next version and the [changelog](CHANGELOG.md). Merge that one to publish the release.
