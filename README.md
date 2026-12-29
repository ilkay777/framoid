# framoid.com

The public site of Framoid, served free by GitHub Pages. Every push to `main` runs `.github/workflows/publish.yml`, which checks everything, builds the site into `_site` and deploys it. A failed check deploys nothing, so the live site stays as it was.

| Address | Folder | What it is |
| --- | --- | --- |
| framoid.com | `front/` | The front page, as finished static files. For now it only opens Pantheon. `404.html` is the "not found" page. |
| framoid.com/about/ | `about/` | The About app, as finished static files. Not there yet. |
| framoid.com/pantheon/ | see below | Pantheon: the Reflections. |

All parts share one address, so `front/` and `about/` may not load scripts from other sites. The build refuses them if they do.

## Pantheon

- `r/<slug>/reflection.json`: one published Reflection. Reflections are written in the Framoid Studio (a claude.ai artifact); this repository only holds the published ones.
- `template/index.html`: the reading app; every Pantheon page except Explore is built from it. `explore/index.html` is the list.
- `app/`: icons, the link preview image and the web app manifest. `balance.json`: Framoid's balance of the gods.
- `tools/`: the shared scripts and `publish.py`, which builds the site. `studio/`: source of the Studio. `firebase/`: a copy of the database rules.

## Publishing (no AI needed)

Publish in the Studio commits `r/<slug>/reflection.json`; the page is live a minute or two later. Without the GitHub connector, put the file in `inbox/`; the workflow moves it to `r/<number>/`.

By hand:

```
python3 tools/publish.py add path/to/reflection.json   # add or replace (slug = "number", lower-cased)
python3 tools/publish.py remove <slug>                 # unpublish
python3 tools/publish.py build                         # build and check everything locally, into _site
```

Then commit and push to `main`.
