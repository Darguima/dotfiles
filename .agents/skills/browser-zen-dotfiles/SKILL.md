---
name: browser-zen-dotfiles
description: >-
  Captures Zen Browser configuration changes into this project's dotfiles.
  Use when the user changes Zen shortcuts, workspaces or Essentials, requests
  exporting Zen settings, or asks to update this skill after changing the
  browser role or configuration script.
license: MIT
compatibility: opencode
---

## What I do:

Export selected settings from the user's Zen profile into the browsers role,
without changing the browser profile or staging files.

## When to use me:

- The user changes Zen settings and wants to save them in the dotfiles.
- The user asks to refresh this skill after changing the implementation.

## Instructions:

### Read the current implementation

Always read these files before acting:

- `roles/browsers/tasks/main.yml`
- `roles/browsers/tasks/zen.yml`
- `roles/browsers/files/zen/configure.py`
- The configuration JSON files beside `configure.py`

Treat the current implementation as the source of truth. Never assume paths,
formats or supported settings remain unchanged.

Never execute `configure.py` during export: it applies repository settings to
the browser and could overwrite the user's changes. Its read-only helper
functions may be imported and reused without calling `main()`.

### Understand the request

Identify which settings the user changed. Ask when the scope is unclear; never
export unrelated settings. Compare the relevant profile data with the
repository configuration. Do not infer changes solely from file modification
times.

If the requested setting is not supported by the current role, explain that
limitation instead of saving a file the role will never apply.

### Find the source profile

Use the profile resolution implemented by `configure.py`; never hardcode a
generated profile directory. The installation default is not necessarily the
profile currently open. If the user identifies another profile, use it
explicitly. Ask if the correct profile is ambiguous.

Do not launch Zen, create profiles or apply configuration during export. If
required files are missing, report the problem and stop.

### Export only the requested settings

- **Shortcuts:** copy the profile's `customKeys.json` to
  `roles/browsers/files/zen/customKeys.json`.
- **Workspaces:** extract the session's `spaces` array into
  `roles/browsers/files/zen/workspaces.json`, preserving identifiers, order and
  configuration.
- **Essentials:** extract tabs marked `zenEssential` into
  `roles/browsers/files/zen/essentials.json`, following the schema consumed by
  `configure.py`.

For Essentials, use the original pinned URL from `_zenPinnedInitialState`, not
the currently visited page. Export one navigation entry and use `index: 1`.
Preserve identifiers, order, container settings and required associations. If
the original URL cannot be determined, ask rather than guessing.

Never export full sessions, ordinary tabs, navigation history, form data, site
storage, cookies, credentials or embedded session images.

If an export changes identifiers referenced by another configuration, explain
the dependency and get agreement on the required update before writing.
Preserve the repository's JSON formatting conventions.

### Finish

Follow the project's approval rules before writing. Do not create backups
unless requested. Never modify the source profile, unrelated files or the Git
index. Never run `git add`, commit or push.

Report the profile used, files copied or regenerated, and files that were
already unchanged. Explicitly state that nothing was staged.

### Update this skill when requested

Re-read the current role, script and configuration schemas. Compare their
behavior with these instructions and revise outdated sections. Update only
this skill unless the user also requests implementation changes. Do not add
support based on assumptions. Summarize the update and leave the Git index
untouched.
