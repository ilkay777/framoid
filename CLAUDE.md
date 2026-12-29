# Pantheon

## Repo, test and deploy

- Repo github.com/ilkay777/pantheon (named framoid until the move to its own address), served on GitHub Pages at pantheon.framoid.com. Commit as `ilkay777 <ilkay.kaya777@gmail.com>` and push to `main`.
- The site is Pantheon only, at the root of its domain, built from `template/`, `explore/`, `app/` (icons, manifest, `404.html`), `balance.json` and `r/*/reflection.json`. The front page, framoid.com, has its own repo.
- The site's address is `SITE` and `BASE` in `tools/publish.py`, `window.FRAMOID_BASE` in `tools/balance.js` (the folder on the domain, the same as `BASE`; empty at the root) and `SITE` in `studio/app.html`; page heads, `app/404.html`, `app/manifest.webmanifest` and `CNAME` spell it out.
- Every push to main runs `.github/workflows/publish.yml`: it moves `inbox/` into `r/` (the only thing it commits), checks everything, builds the site into `_site` and deploys that. A failed check deploys nothing. Built pages and `reflections.json` are never committed. Still `git pull --rebase` before pushing, because the Studio commits too. Other branches don't deploy; use one to hold a change that is waiting for Ilkay's OK.
- Shared scripts: edit `tools/balance.js`, `toolbar.js`, `account.js` and `coherence.js`, then run `python3 tools/sync_balance.py`, which copies them into `template/index.html`, `explore/index.html` and `studio/app.html`. For the Studio, edit only `studio/app.html`, run `python3 studio/build.py`, and commit `app.html`; the built files are git-ignored. The Pantheon coordinator publishes the Studio artifact.
- Test locally with `python3 tools/publish.py build` and `python3 -m http.server -d _site`; pages are at /r/<slug>/.
  - Run Playwright on desktop and phone, in light and dark.
  - Stub accounts with an init script that defines `window.FramoidAccount` (`state`, `isSaved`, `toggleSave`, `open`, `preload`, `signOut`), so account.js skips itself.
  - Framoid's orb animates, so clicks on it need `force=True`.
  - For the Studio, mock `window.claude` (db collections `reflections` and `settings`, sample, mcp).
- Visible changes to the site need before/after screenshots and Ilkay's OK before pushing to main; a `git worktree` of HEAD served on a second port gives the "before". Bug fixes go live directly.
- Check deploys with `gh run list -R ilkay777/pantheon`. For live checks, add `?v=<commit>` to the URL to skip caches.
- A Pages deploy can hang at `actions/deploy-pages` until its 10-minute timeout and block later runs (seen 2026-11-04). Once it times out, re-run only the newest run; each deploy publishes the whole site.
- From a cloud sandbox, the site loads only if the environment's network settings allow pantheon.framoid.com. www.gstatic.com (the Firebase scripts) and the Pages API are blocked, and deleting a remote branch fails. Delete branches at github.com/ilkay777/pantheon/branches.
- Firestore rules allow only known keys in `users/{uid}`. A new field first needs `firebase/firestore.rules` updated and then published in the Firebase console, which the Pantheon coordinator does.
