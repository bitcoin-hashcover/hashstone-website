# hashstone.org

https://hashstone.org

## Local use

    make build            # write _site/
    make serve            # build, serve on :8000, rebuild when a source changes
    make serve PORT=9000
    make clean

`make serve` binds all interfaces. Append `?theme=light` or `?theme=dark` to
the URL to force a theme.

## Editing content

`content.md` is a small markdown subset (the full list is at the top of
`build.py`):

- The block between the `---` lines sets `subtitle` (also used for link
  previews) and `updated` (the date in the footer).
- `## Heading` starts a section; `### Heading` a subsection. Add `{#some-id}`
  after a `##` heading to fix its anchor, otherwise one is derived from the text.
- Lists use `-` or `1.`; indent four spaces to nest.
- `[text](url)`, `` `code` ``, `**strong**`, `*emphasis*`.
- `::: sigs` ... `:::` wraps the signer list.

## Deploying

`.github/workflows/pages.yml` runs `python3 build.py` on every push to
`master` and publishes `_site/` to GitHub Pages. In the repository's
Settings -> Pages, Source must be set to "GitHub Actions".

## Fonts

Body text is Roboto (regular, with bold for headings; Latin subset), served
from `static/fonts/` under the SIL Open Font License. The `@font-face` rules are
in `template.html`.
