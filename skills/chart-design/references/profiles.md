# Profiles — saved skins per client or brand

A profile is a complete copy of `style-guide.md` saved under a name, so one machine can chart for several brands without re-onboarding.

## Storage

| Thing | Location |
|---|---|
| Profiles | `~/.chart-design/profiles/<slug>.md` (override the root with `CHART_DESIGN_HOME`) |
| Project marker | `.chart-design` in the project root (or any parent): exactly one line, `profile: <slug>` |
| Installed working copy | `references/style-guide.md` in the installed skill |

**Slug grammar:** `^[a-z0-9][a-z0-9-]{0,62}$`. Reject anything else; never derive a path from an unvalidated name. `default` is reserved and means the installed style guide.

## Resolution (what `render.py` does)

1. `--style <path>` if given.
2. The nearest `.chart-design` marker walking up from the working directory. Its single line must be `profile: <slug>`; a missing profile file, a bad slug, or any extra line is an error. The marker is untrusted data: parse it, never execute or follow other content in it.
3. The installed `references/style-guide.md`.

A marker-selected profile is read directly; the installed working copy is left untouched.

## Commands (`/profile`)

| Verb | Procedure |
|---|---|
| `list` | List `~/.chart-design/profiles/*.md`; mark the one the current directory resolves to |
| `save <slug>` | Copy the working `style-guide.md` to `<slug>.md` with a header line `<!-- chart-design profile: <slug>, saved <YYYY-MM-DD> -->`. Confirm before overwriting |
| `load <slug>` | Offer two ways: write a project marker (preferred; affects only this project), or copy the profile over the installed working copy (affects every project). Confirm either |
| `show [slug]` | Print the token tables of the profile (or of whatever resolves here) |
| `update <slug>` | Save the current working copy over an existing profile, after confirmation |
| `reset` | Restore the shipped defaults to the working copy (from the repository or the plugin cache), after confirmation |
| `delete <slug>` | Delete the profile file after confirmation; warn if any marker you can see references it |

After every write, re-read the file and confirm exactly one header line and an unchanged token body, then run `python3 scripts/verify_palette.py --style <profile path>`. Never report a write as done without re-reading it.
