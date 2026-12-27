# Mapping between Markdown and plain-ui components

`scripts/render.mjs` reads the manuscript's Markdown and builds the HTML by placing React components of plain-ui (`@knk1313/plain-ui`, https://github.com/knk1313/plain-ui) for each element. Elements with no component (headings, paragraphs, bullet lists, code) are drawn with the classes defined by the rules in plain-ui's `docs/typography.md` and `docs/spacing/`.

`render.mjs` is the code (TypeScript) of [md-renderer](https://github.com/knk1313/md-renderer) bundled with plain-ui and React into one file. Using the skill only requires running it with Node.js; no npm packages need to be installed. The CSS and the page frame are also inside `render.mjs`, and it reads no other files.

## Mapping table

| Markdown | What is drawn | plain-ui component or rule |
| --- | --- | --- |
| `# 見出し` | Page heading (`text-2xl font-semibold`). Only one | `docs/typography.md` |
| The paragraph right after `# ` | Lead sentence (`text-muted-foreground`) | `docs/typography.md` |
| `## 見出し` | Section heading (`text-xl font-semibold`). Within a section `space-y-4`, between sections `space-y-8` | `docs/typography.md`, `docs/spacing/placement.md` |
| `### ` `#### ` | Subheadings (`text-lg font-medium`, `text-base font-medium`) | `docs/typography.md` |
| Paragraph | Reading text (`max-w-prose text-base leading-relaxed`) | `docs/typography.md` |
| `- ` `1. ` | Bullet list (up to 2 levels). A code block indented under an item stays inside that item | `docs/typography.md` |
| Table | Table. Columns where every row is numeric are right-aligned with tabular figures. An overflowing table scrolls horizontally | `Table`, `TableHead`, `TableBody`, `TableRow`, `TableHeaderCell`, `TableCell` |
| `[文字](URL)`, bare URL | TextLink. External sites are `external` (with a mark for opening in a new tab) | `TextLink` |
| `〔1〕` `〔1、3〕` | TextLink to the source list | `TextLink` |
| `〔p.5 §3.2〕` | Location of the evidence (`text-sm text-muted-foreground`) | `docs/typography.md` |
| `> [!NOTE]` | Banner (`info`) | `Banner` |
| `> [!TIP]` | Banner (`success`) | Same as above |
| `> [!IMPORTANT]` | Banner (`interactive`) | Same as above |
| `> [!WARNING]` | Banner (`warning`) | Same as above |
| `> [!CAUTION]` | Banner (`danger`. Read aloud as `alert`) | Same as above |
| `> 補足：...` | Banner (`neutral`) | Same as above |
| `> 原文："..."` | Badge 「原文」 and the quoted sentence inside a Card | `Card`, `Badge` |
| Other quotes with `> ` | Badge 「引用」 and the quoted sentence inside a Card | Same as above |
| `---` | Separator | `Separator` |
| `` `コード` ``, code block | `font-mono` text. A block has the same surface as a Card | `docs/typography.md` |
| Numbered list under `## 出典` | Source list. The title is a link that opens in a new tab, with the site name written below | `TextLink`. The layout matches 「見つけたページ」 of `WebSearchResults` (because the component as is displays folded and cannot be jumped to from the body) |
| 4 or more `## ` | Table of contents (list of links inside a Card) | `Card` |

## Colors and typeface

- Colors and classes: the md-renderer build makes them from Tailwind CSS v4 and plain-ui's `tokens.css` and embeds them in `render.mjs`. Only the classes that appear in the components used and in md-renderer's plain-ui theme are included
- Typeface: plain-ui loads Noto Sans JP from an npm package, but a single HTML file cannot hold font files, so it is loaded from Google Fonts

## Changing the conversion

Add components or notation in md-renderer, and add the tests to md-renderer too. md-renderer's GitHub Actions raises the plain-ui version every day, so do not pin it by hand. Export the resulting `render.mjs` to this repository and commit it. When you add notation, also fix this mapping table.

```bash
# md-renderer の main で
npm ci
npm run build && npm test
node build.mjs --out ../research-report/skills/research-report/scripts
```
