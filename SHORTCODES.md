# Local shortcodes

Shortcodes defined in `layouts/shortcodes/` that ship with neither Hugo nor Blowfish.
For the built-in ones (`figure`, `lead`, `katex`, `github`, …) see the
[Blowfish docs](https://blowfish.page/docs/shortcodes/).

`github` is also overridden locally, but only to add a trailing `<br>`. It is used exactly
as documented by Blowfish.

---

## `big_text_nico`

A large pull-quote in the theme's primary colour, used to set a key question or statement
apart from the body text. The inner content is rendered as Markdown.

```markdown
{{< big_text_nico >}}
How could subtle changes in the atomic configuration lead to such drastic changes?
{{< /big_text_nico >}}
```

No parameters. It looks like Blowfish's `lead`, with a coloured, larger font and more space
below.

---

## `getty`

Embeds a Getty Images photo through Getty's free embed widget. The widget script itself is
loaded once per page by `layouts/partials/footer.html`.

```markdown
{{< getty id="AbCdEfGhIjKlMnOpQrStUv" sig="xYz123...=" item="1234567890" >}}
```

| Param  | Required | Default | Notes |
|--------|----------|---------|-------|
| `id`   | yes      |         | The `id` value in Getty's embed code |
| `sig`  | yes      |         | The `sig` value in Getty's embed code |
| `item` | yes      |         | The numeric image ID (the `items` value in the embed code) |
| `w`    | no       | `594px` | Width |
| `h`    | no       | `395px` | Height |

To get the values, click **Embed** (`</>`) on the image's Getty page and copy `id`, `sig`
and `items` from the snippet it gives you.

---

## `swatch`

A small inline colour chip that sits in a line of text.

```markdown
The colour {{< swatch "#7f00ff" >}} lies outside the gamut.
{{< swatch color="#ffffff" shape="square" size="1.2em" title="white" >}}
```

| Param            | Required | Default         | Notes |
|------------------|----------|-----------------|-------|
| `color` / 1st arg | yes     |                 | Any CSS colour: hex, `rgb()`, or a name. The build fails if missing. |
| `shape`          | no       | `circle`        | `circle` or `square` (slightly rounded corners) |
| `size`           | no       | `0.9em`         | Width and height. `em` units scale with the surrounding text. |
| `title`          | no       | the colour value | Hover tooltip and screen-reader label |

Styling: `.swatch*` rules at the end of `assets/css/custom.css`. Each swatch has a faint
outline (dark in light mode, light in dark mode) so it stays visible when its colour matches
the page background.

---

## `wikipedia`

A clickable card linking to a Wikipedia article. It shows the article title, the first
paragraph of its intro, and its lead image, all fetched from the MediaWiki API **at build
time**.

```markdown
{{< wikipedia "Graphene" >}}
{{< wikipedia article="https://fr.wikipedia.org/wiki/Graphène" >}}
{{< wikipedia article="Pierre Curie" image="Pierre_Curie_by_Dujardin_c1906.jpg" >}}
```

| Param             | Default           | Notes |
|-------------------|-------------------|-------|
| `article` / 1st arg | (required)      | Article title, or a full `wikipedia.org` URL. With a URL, the language comes from the host. |
| `lang`            | `en`              | Wiki language code. Ignored when a full URL is given. |
| `title`           | article title     | Overrides the card heading |
| `text`            | intro paragraph   | Overrides the blurb |
| `chars`           | `240`             | Maximum blurb length before truncation |
| `image`           | article lead image | A Commons/local file name or a full image URL |
| `width`           | `320`             | Requested thumbnail width in px |
| `imagePosition`   | `right`           | `right` or `left` |
| `showImage`       | `true`            | `false` gives a text-only card |
| `license`         | `free`            | `free` skips fair-use lead images. Use `any` to allow them. |

Notes:

- API responses are cached in `resources/`. If a lookup fails (offline, typo in the title),
  Hugo prints a warning and the card falls back to a plain link. The build does not break.
- On narrow screens the image stacks above the text.
- Styling: `.wiki-card*` rules in `assets/css/custom.css`.
