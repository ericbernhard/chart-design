# Security

Report a vulnerability privately through GitHub's **Security → Report a vulnerability** on this repository. Please don't open a public issue for it.

Scope worth reporting: anything that lets a dataset, spec, style guide, profile marker or fetched page execute code, write outside the paths the user chose, or inject script into a rendered chart. The renderer escapes every text value it writes into SVG and HTML; `self_check.py` fails any chart containing a script.
