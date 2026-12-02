// ブロックの並び（parse.ts）を、plain-ui の部品で描く。
// 部品にない要素（見出し、段落、箇条書き、コード）は、plain-ui の docs/typography.md と docs/spacing/ の決まりのクラスで描く。
import type { ReactNode } from "react";
import {
  Badge,
  Banner,
  Card,
  Separator,
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeaderCell,
  TableRow,
} from "@knk1313/plain-ui/components";
import { Inline, Link, plainText } from "./inline.js";
import type { Block, Doc, List, Source } from "./parse.js";

/** 読ませる文章。1行は max-w-prose まで */
function Paragraph({ text }: { text: string }) {
  return (
    <p className="max-w-prose text-base leading-relaxed">
      <Inline text={text} />
    </p>
  );
}

/** 2段までの箇条書き */
function ListView({ list }: { list: List }) {
  const Tag = list.ordered ? "ol" : "ul";
  return (
    <Tag className={`max-w-prose space-y-1 pl-6 text-base leading-relaxed ${list.ordered ? "list-decimal" : "list-disc"}`}>
      {list.items.map((item, k) => (
        <li key={k}>
          <Inline text={item.text} />
          {item.children.map((child, c) => (
            <ListView key={c} list={child} />
          ))}
        </li>
      ))}
    </Tag>
  );
}

/** 表。数値の列は見出しも右寄せにし、桁の幅をそろえる。小さい画面で横にはみ出す表は、外側で横に送る */
function TableView({ head, rows, numeric }: { head: string[]; rows: string[][]; numeric: number[] }) {
  const isNum = (i: number) => numeric.includes(i);
  return (
    <div className="overflow-x-auto">
      <Table>
        <TableHead>
          <TableRow>
            {head.map((cell, i) => (
              <TableHeaderCell key={i} className={isNum(i) ? "text-right" : undefined}>
                <Inline text={cell} />
              </TableHeaderCell>
            ))}
          </TableRow>
        </TableHead>
        <TableBody>
          {rows.map((row, r) => (
            <TableRow key={r}>
              {row.map((cell, i) => (
                <TableCell key={i} className={isNum(i) ? "whitespace-nowrap text-right tabular-nums" : undefined}>
                  <Inline text={cell} />
                </TableCell>
              ))}
            </TableRow>
          ))}
        </TableBody>
      </Table>
    </div>
  );
}

/** 出典の文をそのまま引くときの面。plain-ui に引用の部品はないので、Card の中に出どころを示す Badge と文を置く */
function Quote({ label, paragraphs, lang }: { label: string; paragraphs: string[]; lang?: string }) {
  return (
    <Card>
      <figure className="space-y-2">
        <figcaption>
          <Badge>{label}</Badge>
        </figcaption>
        <blockquote className="max-w-prose space-y-4 text-base leading-relaxed" lang={lang}>
          {paragraphs.map((text, k) => (
            <p key={k}>
              <Inline text={text} />
            </p>
          ))}
        </blockquote>
      </figure>
    </Card>
  );
}

/**
 * 出典の一覧。WebSearchResults の「見つけたページ」の並べ方（題を新しいタブで開くリンクにし、その下にサイトの名前を書く）にする。
 * 本文の〔1〕から飛べるように、項目に id を付ける
 */
function SourceList({ items }: { items: Source[] }) {
  return (
    <ol className="max-w-prose list-decimal space-y-2 pl-6 text-sm leading-relaxed">
      {items.map((s) => (
        <li key={s.num} id={`src-${s.num}`} className="min-w-0">
          <p className="break-words">{s.url ? <Link href={s.url}>{s.title}</Link> : <Inline text={s.title} />}</p>
          {s.rest && (
            <p className="break-words text-muted-foreground">
              <Inline text={s.rest} />
            </p>
          )}
        </li>
      ))}
    </ol>
  );
}

function BlockView({ block }: { block: Block }): ReactNode {
  switch (block.kind) {
    case "heading":
      // h4 は本文と同じ大きさで太さだけ変え、見出しの大きさを3段階に収める
      return block.level === 3 ? (
        <h3 className="text-lg font-medium leading-normal">
          <Inline text={block.text} />
        </h3>
      ) : (
        <h4 className="text-base font-medium leading-normal">
          <Inline text={block.text} />
        </h4>
      );
    case "paragraph":
      return <Paragraph text={block.text} />;
    case "code":
      return (
        <pre className="overflow-x-auto rounded-lg border bg-card p-4 font-mono text-sm leading-relaxed">
          <code>{block.text}</code>
        </pre>
      );
    case "separator":
      return <Separator />;
    case "table":
      return <TableView head={block.head} rows={block.rows} numeric={block.numeric} />;
    case "banner":
      return (
        <Banner variant={block.variant}>
          {block.paragraphs.map((text, k) => (
            <p key={k}>
              <Inline text={text} />
            </p>
          ))}
        </Banner>
      );
    case "quote":
      return <Quote label={block.label} paragraphs={block.paragraphs} lang={block.lang} />;
    case "list":
      return <ListView list={block.list} />;
    case "sources":
      return <SourceList items={block.items} />;
  }
}

function Blocks({ blocks }: { blocks: Block[] }) {
  return (
    <>
      {blocks.map((block, k) => (
        <BlockView key={k} block={block} />
      ))}
    </>
  );
}

/** 節が4個以上のときに付ける目次。Card の中に、節へのリンクを並べる */
function Toc({ doc }: { doc: Doc }) {
  return (
    <Card>
      <nav aria-label="目次" className="space-y-2">
        <p className="text-sm text-muted-foreground">目次</p>
        <ol className="list-decimal space-y-1 pl-6 text-sm leading-relaxed">
          {doc.sections.map((s) => (
            <li key={s.id}>
              {/* 見出しの中のリンクを、目次のリンクの中に入れ子にしないため、記法を外した文字にする */}
              <Link href={`#${s.id}`}>{plainText(s.title)}</Link>
            </li>
          ))}
        </ol>
      </nav>
    </Card>
  );
}

export function Report({ doc, date }: { doc: Doc; date: string }) {
  const info = `作成日：${date}` + (doc.sourceCount ? `　出典：${doc.sourceCount}件` : "");
  return (
    <main className="mx-auto max-w-3xl space-y-8 p-4 md:p-6">
      <header className="space-y-2">
        <h1 className="text-2xl font-semibold leading-normal">
          <Inline text={doc.title} />
        </h1>
        {doc.lead && (
          <p className="max-w-prose text-base leading-relaxed text-muted-foreground">
            <Inline text={doc.lead} />
          </p>
        )}
        {/* 12px は注釈とメタ情報だけに使う */}
        <p className="text-xs text-muted-foreground">{info}</p>
      </header>
      {doc.sections.length >= 4 && <Toc doc={doc} />}
      {doc.preamble.length > 0 && (
        <div className="space-y-4">
          <Blocks blocks={doc.preamble} />
        </div>
      )}
      {doc.sections.map((s) => (
        // 節の中（見出しと本文、段落どうし）は space-y-4、節どうしは space-y-8
        <section key={s.id} aria-labelledby={s.id} className="space-y-4">
          <h2 id={s.id} className="text-xl font-semibold leading-normal">
            <Inline text={s.title} />
          </h2>
          <Blocks blocks={s.blocks} />
        </section>
      ))}
    </main>
  );
}
