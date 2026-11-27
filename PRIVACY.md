# Privacy

Chart Design runs locally. It collects nothing and sends nothing anywhere on its own.

Network use, all of it optional or user-initiated:

| When | What | To |
|---|---|---|
| A rendered chart is opened in a browser (default `web` font source) | One stylesheet request and font files | `fonts.googleapis.com`, `fonts.gstatic.com` |
| You ask to import a Google Sheet or other https URL | One GET of that URL | The host you named |
| You ask to onboard from a website (after a trust confirmation) | The page and its stylesheets | The site you named |

Render with `--system-fonts` (or set `Font source: system` in the style guide) for charts that make no network request at all. Your data stays in the files you create; nothing is uploaded.
