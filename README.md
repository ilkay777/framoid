# pantheon.framoid.com

The public site of Pantheon: the Reflections, served free by GitHub Pages. Every push to `main` runs `.github/workflows/publish.yml`, which checks everything, builds the site into `_site` and deploys it. A failed check deploys nothing, so the live site stays as it was.

The front page, framoid.com, has its own repository.

| Address | Built from |
| --- | --- |
| pantheon.framoid.com | `template/index.html`, starting at the newest Reflection |
| pantheon.framoid.com/r/&lt;slug&gt;/ | `template/index.html` and `r/<slug>/reflection.json` |
| pantheon.framoid.com/explore/ | `explore/index.html`, the list |
| anything else | `app/404.html`, the "not found" page |

## Folders

- `r/<slug>/reflection.json`: one published Reflection. Reflections are written in the Framoid Studio (a claude.ai artifact); this repository only holds the published ones.
- `template/index.html`: the reading app; every page except Explore is built from it. `explore/index.html` is the list.
- `app/`: icons, the link preview image, the web app manifest and the "not found" page, copied to the root of the site. `balance.json`: Framoid's balance of the gods.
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
