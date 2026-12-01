"""plain-ui のコンポーネントを、Python の文字列で描く。

レポートの HTML を AI に書かせず、コードだけで作るための部品の集まりである。
各関数は、plain-ui の React のコンポーネントが出す要素とクラスを、そのまま写している。
クラスの名前は Tailwind のものなので、見た目は assets/utilities.css（使うクラスだけを定義した小さな CSS）と、
assets/tokens.css（plain-ui の色の変数）で決まる。

写したもとのファイルは、関数ごとに「出典」として書く。どれも knk1313/plain-ui の components/ の下にある。
plain-ui の部品のクラスが変わったら、ここの関数を合わせて直し、tests/test_scripts.py を流す。

部品にない要素（見出し、段落、箇条書き）は、plain-ui の docs/typography.md と docs/spacing/ の決まりに合わせる。
"""
from __future__ import annotations

import html

# 状態の色のくくり（plain-ui の lib/variant.ts の StatusVariant）
VARIANTS = ("interactive", "danger", "success", "warning", "info", "inactive", "neutral")

# lucide のアイコン（plain-ui は lucide-react を使う）。24×24 の線の図形だけを写す
_ICON_PATHS = {
    "info": '<circle cx="12" cy="12" r="10"/><path d="M12 16v-4"/><path d="M12 8h.01"/>',
    "circle-alert": '<circle cx="12" cy="12" r="10"/><line x1="12" x2="12" y1="8" y2="12"/><line x1="12" x2="12.01" y1="16" y2="16"/>',
    "circle-check": '<circle cx="12" cy="12" r="10"/><path d="m9 12 2 2 4-4"/>',
    "triangle-alert": '<path d="m21.73 18-8-14a2 2 0 0 0-3.48 0l-8 14A2 2 0 0 0 4 21h16a2 2 0 0 0 1.73-3"/><path d="M12 9v4"/><path d="M12 17h.01"/>',
    "external-link": '<path d="M15 3h6v6"/><path d="M10 14 21 3"/><path d="M18 13v6a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2h6"/>',
}


def esc(text: str) -> str:
    return html.escape(text, quote=False)


def attr(text: str) -> str:
    return html.escape(text, quote=True)


def icon(name: str, cls: str) -> str:
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
        f'stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" class="{cls}">'
        f"{_ICON_PATHS[name]}</svg>"
    )


# ---- 文字（docs/typography.md） ----

def page_heading(inner: str) -> str:
    """ページ見出し（h1）。1つの画面に1つだけ。"""
    return f'<h1 class="text-2xl font-semibold leading-normal">{inner}</h1>'


def section_heading(sid: str, inner: str) -> str:
    """セクション見出し（h2）。"""
    return f'<h2 id="{attr(sid)}" class="text-xl font-semibold leading-normal">{inner}</h2>'


def sub_heading(level: int, inner: str) -> str:
    """小見出し（h3）。h4 は本文と同じ大きさの太さだけ変えた見出しにして、大きさを3段階に収める。"""
    if level == 3:
        return f'<h3 class="text-lg font-medium leading-normal">{inner}</h3>'
    return f'<h{level} class="text-base font-medium leading-normal">{inner}</h{level}>'


def paragraph(inner: str) -> str:
    """読ませる文章。1行は max-w-prose まで。"""
    return f'<p class="max-w-prose text-base leading-relaxed">{inner}</p>'


def lead(inner: str) -> str:
    """見出しの下のリード文。本文より一歩引いた色にする。"""
    return f'<p class="max-w-prose text-base leading-relaxed text-muted-foreground">{inner}</p>'


def meta(inner: str) -> str:
    """作成日などのメタ情報。12px は注釈とメタ情報だけに使う。"""
    return f'<p class="text-xs text-muted-foreground">{inner}</p>'


def location(inner: str) -> str:
    """根拠の場所（〔p.5 §3.2〕）。本文の中の補助的な文字。"""
    return f'<span class="text-sm text-muted-foreground">〔{inner}〕</span>'


def inline_code(text: str) -> str:
    return f'<code class="rounded-sm bg-muted px-1 font-mono text-sm">{esc(text)}</code>'


def code_block(text: str) -> str:
    return (
        '<pre class="overflow-x-auto rounded-lg border bg-card p-4 font-mono text-sm leading-relaxed">'
        f"<code>{esc(text)}</code></pre>"
    )


def strong(inner: str) -> str:
    """強調は太さで表す（色では強調しない）。"""
    return f'<strong class="font-semibold">{inner}</strong>'


def list_open(ordered: bool) -> str:
    kind = "list-decimal" if ordered else "list-disc"
    tag = "ol" if ordered else "ul"
    return f'<{tag} class="max-w-prose {kind} space-y-1 pl-6 text-base leading-relaxed">'


# ---- 部品（components/） ----

def text_link(href: str, inner: str, external: bool | None = None) -> str:
    """本文の中のリンク。出典：components/text-link/TextLink.tsx

    外部のサイトは新しいタブで開き、印のアイコンと読み上げ用の「（新しいタブで開く）」を付ける。
    """
    if external is None:
        external = href.startswith(("http://", "https://"))
    cls = "rounded-sm text-interactive-text underline visited:text-interactive-visited outline-none focus-visible:ring-2 focus-visible:ring-ring"
    if not external:
        return f'<a href="{attr(href)}" class="{cls}">{inner}</a>'
    return (
        f'<a href="{attr(href)}" target="_blank" rel="noopener noreferrer" class="{cls}">{inner}'
        + icon("external-link", "ml-1 inline size-[1.25em] align-text-bottom")
        + '<span class="sr-only">（新しいタブで開く）</span></a>'
    )


def badge(text: str, variant: str = "neutral") -> str:
    """状態を短く示すバッジ。押せない。出典：components/badge/Badge.tsx"""
    surfaces = {
        "interactive": "bg-interactive-surface text-interactive-surface-foreground",
        "danger": "bg-danger-surface text-danger-surface-foreground",
        "success": "bg-success-surface text-success-surface-foreground",
        "warning": "bg-warning-surface text-warning-surface-foreground",
        "info": "bg-info-surface text-info-surface-foreground",
        "inactive": "bg-inactive-surface text-inactive-surface-foreground",
        "neutral": "bg-muted text-muted-foreground",
    }
    return (
        '<span class="inline-flex items-center whitespace-nowrap rounded-sm px-2 py-1 text-xs leading-none '
        f'{surfaces[variant]}">{esc(text)}</span>'
    )


def banner(variant: str, inner: str) -> str:
    """文脈の中の注意やお知らせ。色だけでなくアイコンでも示す。

    出典：components/banner/Banner.tsx と lib/icon-message.tsx
    """
    surfaces = {
        "interactive": "bg-interactive-surface text-interactive-surface-foreground",
        "danger": "bg-danger-surface text-danger-surface-foreground",
        "success": "bg-success-surface text-success-surface-foreground",
        "warning": "bg-warning-surface text-warning-surface-foreground",
        "info": "bg-info-surface text-info-surface-foreground",
        "inactive": "bg-inactive-surface text-inactive-surface-foreground",
        "neutral": "bg-muted text-foreground",
    }
    icon_colors = {
        "interactive": "text-interactive-surface-icon",
        "danger": "text-danger-surface-icon",
        "success": "text-success-surface-icon",
        "warning": "text-warning-surface-icon",
        "info": "text-info-surface-icon",
        "inactive": "text-inactive-surface-icon",
        "neutral": "text-icon",
    }
    icons = {
        "interactive": "info",
        "danger": "circle-alert",
        "success": "circle-check",
        "warning": "triangle-alert",
        "info": "info",
        "inactive": "info",
        "neutral": "info",
    }
    role = "alert" if variant == "danger" else "status"
    return (
        f'<div role="{role}" class="flex items-start gap-2 text-sm leading-relaxed rounded-md p-4 {surfaces[variant]}">'
        '<span class="flex h-lh w-5 shrink-0 items-center justify-start">'
        + icon(icons[variant], f"size-4 {icon_colors[variant]}")
        + f'</span><div class="space-y-4">{inner}</div></div>'
    )


def card(inner: str, extra: str = "") -> str:
    """関連する情報をまとめる面。影は付けない。出典：components/card/Card.tsx

    extra は外側の配置（余白の段階）だけに使う。
    """
    cls = "rounded-lg border bg-card p-4 text-card-foreground"
    return f'<div class="{cls}{" " + extra if extra else ""}">{inner}</div>'


def separator() -> str:
    """見た目だけの区切り線。出典：components/separator/Separator.tsx"""
    return '<hr aria-hidden="true" class="shrink-0 border-t">'


def table(head: list[str], rows: list[list[str]], numeric: set[int]) -> str:
    """表。見出しの行は muted の面、行は border-b の線で区切り、縞模様は付けない。

    出典：components/table/Table.tsx。数値の列は見出しも右寄せにし、桁の幅をそろえる（docs/typography.md の揃え）。
    小さい画面で横にはみ出す表は、外側で横に送れるようにする。
    """
    def th(i: int, inner: str) -> str:
        align = "text-right" if i in numeric else "text-left"
        return (
            f'<th scope="col" class="whitespace-nowrap px-4 py-2 text-sm font-medium leading-tight '
            f'text-muted-foreground {align}">{inner}</th>'
        )

    def td(i: int, inner: str) -> str:
        extra = " whitespace-nowrap text-right tabular-nums" if i in numeric else ""
        return f'<td class="px-4 py-2 leading-tight{extra}">{inner}</td>'

    out = ['<div class="overflow-x-auto"><table class="w-full border-collapse text-sm">']
    out.append('<thead class="bg-muted"><tr class="border-b">' + "".join(th(i, c) for i, c in enumerate(head)) + "</tr></thead>")
    out.append("<tbody>")
    for r in rows:
        out.append('<tr class="border-b">' + "".join(td(i, c) for i, c in enumerate(r)) + "</tr>")
    out.append("</tbody></table></div>")
    return "".join(out)


def quote(label: str, inner: str, lang: str | None = None) -> str:
    """出典の文をそのまま引くときの面。Card の中に、出どころを示すバッジと文を置く。

    plain-ui に引用の部品はないので、Card と Badge の組み合わせで描く。
    """
    lang_attr = f' lang="{attr(lang)}"' if lang else ""
    return card(
        '<figure class="space-y-2">'
        f"<figcaption>{badge(label)}</figcaption>"
        f'<blockquote class="max-w-prose text-base leading-relaxed"{lang_attr}>{inner}</blockquote>'
        "</figure>"
    )


def toc(entries: list[tuple[str, str]]) -> str:
    """目次。Card の中に、節へのリンクを並べる。"""
    items = "".join(f'<li>{text_link("#" + sid, inner, external=False)}</li>' for sid, inner in entries)
    return card(
        '<nav aria-label="目次" class="space-y-2">'
        '<p class="text-sm text-muted-foreground">目次</p>'
        f'<ol class="list-decimal space-y-1 pl-6 text-sm leading-relaxed">{items}</ol></nav>'
    )


def source_list(items: list[tuple[str, str, str, str]]) -> str:
    """出典の一覧。項目は (番号, 題のHTML, URL, サイトの名前と補足のHTML)。

    出典：components/web-search-results/WebSearchResults.tsx の「見つけたページ」の並べ方
    （題を新しいタブで開くリンクにし、その下にサイトの名前を書く）。
    """
    lis = []
    for num, title, url, site in items:
        head = text_link(url, title) if url else title
        site_html = f'<p class="break-words text-muted-foreground">{site}</p>' if site else ""
        lis.append(f'<li id="src-{attr(num)}" class="min-w-0"><p class="break-words">{head}</p>{site_html}</li>')
    return f'<ol class="max-w-prose list-decimal space-y-2 pl-6 text-sm leading-relaxed">{"".join(lis)}</ol>'


def section(sid: str, inner: str) -> str:
    """節。見出しと本文、段落どうしの間は M（space-y-4）。"""
    return f'<section aria-labelledby="{attr(sid)}" class="space-y-4">{inner}</section>'
