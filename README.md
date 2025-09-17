# json2jcm

Turn a JSON string/file into a **Jira-safe** expandable HTML snippet:

- Uses `<details>/<summary>` (no CSS/JS required)
- Arrow `▶` is part of the `<summary>` text (not a CSS marker)
- Indentation uses **fullwidth spaces** (U+3000) so Jira does not collapse it
- Vertical alignment uses **box-drawing glyphs** (`├─`, `└─`, `│`) so siblings align vertically
- Output is a **snippet** (not a full HTML page). Paste directly into a Jira comment (not a code block)

> Target: Jira Server/DC 8.20.x without extra plugins.

## Install (editable)
```bash
pip install -e .
```

## CLI
```bash
# From a JSON string
json2jcm --format jira-details --string '{"user":{"name":"Alice","id":12,"roles":["admin","editor"]},"items":[{"id":101},{"id":102}]}'

# From a file
json2jcm --format jira-details --file sample.json --sort-keys

# From stdin
cat sample.json | json2jcm --format jira-details
```

### What to paste into Jira
- The CLI prints a plain HTML snippet. Copy it and paste into the Jira comment editor **as normal text** (do not wrap in code fences).
- Save the comment. You should see clickable `▶` summaries and properly aligned indentation/branches.

### Notes
- We deliberately avoid `<style>` or CSS, because Jira sanitizes comments and may strip styles.
- Fullwidth spaces (U+3000) provide stable indentation width.
- Box-drawing characters provide vertical alignment without CSS.

## License
MIT
