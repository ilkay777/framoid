# Framoid Studio (source)

The Studio is a claude.ai artifact: https://claude.ai/artifact/XE2asYKpzc8BVdZ13UYnEx (slug f4c3ce13-060d-4e0a-a1a7-791c4f54a545).
It only works inside claude.ai; this folder is its source, kept here for history.

The artifact is ONE self-contained file (separate files failed to load in some claude.ai views).
- `app.html`: the Studio app (shaping chat, writing, revising, publishing handoff), with an empty `studio-files` block.
- `rules.md`: the Pantheon rules sent to Claude with every call. Keep it in step with PANTHEON_CONCEPT_EN.md and the project instructions.
- `shape.json`: the sample Reflection without number/date/schema, used as the shape example.
- `build.py`: inlines rules.md, shape.json and template.html into app.html, writing index.html.

To republish: `cp ../template/index.html template.html && python3 build.py`, then publish only `index.html` to the artifact (mode replace). Do not commit the generated index.html or template.html.

Capabilities: `sample` (Claude on the viewer's plan), `db` with rule `{path: "", read: "owner", write: "owner"}`, and `mcp` with `{server: "GitHub", tools: ["push_files"]}`.

Publishing: with the user's claude.ai custom connector "GitHub" (GitHub's remote MCP server, https://api.githubcopilot.com/mcp/), Publish and "Publish several" commit `r/<slug>/reflection.json` for each chosen Reflection in one `push_files` call to ilkay777/pantheon main; the site workflow checks and deploys. Without the connector, the sheet falls back to the copy-and-commit steps (new inbox file the first time, the page's own file after that).
Data: collection `reflections`, one document per session: id, status (shaping | written | sent), number, turns, proposal, reflection, revisions, timestamps, and optionally `origin: "scout"` plus `context {brief, sources[{title,url}], preparedAt}` when a project session prepared the Subject with web research. The brief is shown as a Background card and sent with every Claude call for that session. When the Reflection is written it is also stored in the Reflection as `subject.background {brief, sources, preparedAt}` (schema 5), so it shows under "Show more" and goes to pantheon.framoid.com; older scout Reflections get it added when opened. `shape.json` deliberately has no background: Claude never writes it.
Scout Subjects are generalized (names of countries, people, groups, brands and dates replaced by the features that matter). The user's original, specific Subject is stored as `specific {title, statement, brief, sources}` and shown only as a folded "Origin" card in the session. It is never sent to Claude (prompts read only `proposal`, `context`, `turns` and `reflection`) and never published.

Scout sessions (`origin: "scout"`, not yet written) open as an editable Subject card: title and statement (edits save to `proposal`), the Background underneath, the folded Origin card, and Write this Reflection. The chat below is only for asking Claude to change the Subject; it is sent the current Subject, and a new proposal updates the card. The scout's opening turns are hidden and never sent.
