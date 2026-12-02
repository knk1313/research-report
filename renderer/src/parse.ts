// 調査レポートの原稿（Markdown）を、ブロックの並びに分ける。
// 行内の記法（太字、リンク、出典の番号など）は、ここでは文字列のまま残し、描くとき（inline.tsx）に読む。
// 記法と plain-ui の部品の対応は skills/research-report/references/components.md に書く。

export type StatusVariant = "interactive" | "danger" | "success" | "warning" | "info" | "inactive" | "neutral";

export interface List {
  ordered: boolean;
  items: ListItem[];
}

export interface ListItem {
  text: string;
  children: List[];
}

export interface Source {
  num: number;
  /** 題。URL がないときは、行内の記法を含む文 */
  title: string;
  url: string;
  /** サイトの名前と日付など */
  rest: string;
}

export type Block =
  | { kind: "heading"; level: 3 | 4; text: string }
  | { kind: "paragraph"; text: string }
  | { kind: "code"; text: string }
  | { kind: "separator" }
  | { kind: "table"; head: string[]; rows: string[][]; numeric: number[] }
  | { kind: "banner"; variant: StatusVariant; paragraphs: string[] }
  | { kind: "quote"; label: string; paragraphs: string[]; lang?: string }
  | { kind: "list"; list: List }
  | { kind: "sources"; items: Source[] };

export interface Section {
  id: string;
  title: string;
  blocks: Block[];
}

export interface Doc {
  title: string;
  lead: string;
  preamble: Block[];
  sections: Section[];
  sourceCount: number;
}

const SOURCES_HEADING = "出典";
const CALLOUTS: Record<string, StatusVariant> = {
  NOTE: "info",
  TIP: "success",
  IMPORTANT: "interactive",
  WARNING: "warning",
  CAUTION: "danger",
};
const NUM_CELL =
  /^[\s(（]*[-+−±]?[¥$￥]?[\d.,]+\s*(%|％|pt|ms|s|x|×|倍|件|人|円|万円|億円|万|億|社|校|回|日|年|か月|ヶ月|M|B|K|k)?[\s)）]*$/;
const LIST_ITEM = /^(\s*)([-*]|\d+[.)])\s+(.*)$/;
const BLOCK_START = /^\s*(#{1,4}\s|>|\||```|[-*]\s|\d+[.)]\s)/;
const JA_END = /[　-鿿＀-￯]$/;

/** 日本語の行どうしは空白なしで、英語の行どうしは空白でつなぐ */
export function joinLines(lines: string[]): string {
  let out = lines[0] ?? "";
  for (const line of lines.slice(1)) {
    out += (JA_END.test(out) ? "" : " ") + line;
  }
  return out;
}

/** 空行で区切った行のまとまりを、段落の文の並びにする */
function paragraphs(lines: string[]): string[] {
  const out: string[] = [];
  let buf: string[] = [];
  for (const line of [...lines, ""]) {
    if (line.trim()) {
      buf.push(line.trim());
    } else if (buf.length) {
      out.push(joinLines(buf));
      buf = [];
    }
  }
  return out;
}

function splitCells(row: string): string[] {
  let r = row.trim();
  if (r.startsWith("|")) r = r.slice(1);
  if (r.endsWith("|") && !r.endsWith("\\|")) r = r.slice(0, -1);
  return r.split(/(?<!\\)\|/).map((c) => c.trim().replace(/\\\|/g, "|"));
}

function parseTable(rows: string[]): Block {
  const head = splitCells(rows[0]);
  const hasRule = rows.length > 1 && /^\s*\|?\s*:?-{3,}/.test(rows[1]);
  const body = (hasRule ? rows.slice(2) : rows.slice(1)).map(splitCells);
  // 値がすべて数値の列は、見出しも右寄せにする（1列目は行の見出しなので除く）
  const numeric: number[] = [];
  for (let i = 1; i < head.length; i++) {
    if (body.length && body.every((r) => i < r.length && NUM_CELL.test(r[i]))) numeric.push(i);
  }
  const rowsOut = body.map((r) => [...r, ...Array<string>(Math.max(0, head.length - r.length)).fill("")]);
  return { kind: "table", head, rows: rowsOut, numeric };
}

function parseQuote(lines: string[]): Block {
  const first = lines[0]?.trim() ?? "";
  const callout = first.match(/^\[!(NOTE|TIP|IMPORTANT|WARNING|CAUTION)\]\s*(.*)$/);
  if (callout) {
    const rest = [...(callout[2] ? [callout[2]] : []), ...lines.slice(1)];
    return { kind: "banner", variant: CALLOUTS[callout[1]], paragraphs: paragraphs(rest) };
  }
  const text = lines.map((l) => l.trim()).join(" ").trim();
  const original = text.match(/^原文[：:]\s*(.*)$/);
  if (original) {
    const body = original[1];
    // 英語の引用は、読み上げで英語として読ませる
    const ascii = [...body].filter((c) => c.charCodeAt(0) < 128).length;
    const lang = ascii / Math.max([...body].length, 1) > 0.8 ? "en" : undefined;
    return { kind: "quote", label: "原文", paragraphs: [body], lang };
  }
  const outside = text.match(/^論文外の補足[：:]\s*(.*)$/);
  if (outside) return { kind: "banner", variant: "warning", paragraphs: [`論文外の補足：${outside[1]}`] };
  const note = text.match(/^補足[：:]\s*(.*)$/);
  if (note) return { kind: "banner", variant: "neutral", paragraphs: [note[1]] };
  return { kind: "quote", label: "引用", paragraphs: paragraphs(lines) };
}

function indentOf(s: string): number {
  return s.replace(/\t/g, "    ").length;
}

/** 2段までの入れ子に対応した箇条書き */
function parseList(lines: string[]): List {
  const root: List = { ordered: false, items: [] };
  const stack: { indent: number; list: List }[] = [];
  let last: ListItem | undefined;
  for (const line of lines) {
    const m = line.match(LIST_ITEM);
    if (!m) {
      if (last) last.text = joinLines([last.text, line.trim()]);
      continue;
    }
    const indent = indentOf(m[1]);
    const ordered = /^\d/.test(m[2]);
    if (!stack.length) {
      root.ordered = ordered;
      stack.push({ indent, list: root });
    } else if (indent > stack[stack.length - 1].indent && last) {
      const child: List = { ordered, items: [] };
      last.children.push(child);
      stack.push({ indent, list: child });
    } else {
      while (stack.length > 1 && indent < stack[stack.length - 1].indent) stack.pop();
    }
    last = { text: m[3], children: [] };
    stack[stack.length - 1].list.items.push(last);
  }
  return root;
}

/** 出典の1項目 `[題](URL) — サイトの名前、日付` を、題、URL、残りに分ける */
function parseSource(num: number, text: string): Source {
  const m = text.match(/^\[([^\]]+)\]\((https?:\/\/[^)\s]+)\)\s*(?:[—–-]+|：|:)?\s*(.*)$/);
  if (m) return { num, title: m[1], url: m[2], rest: m[3] };
  return { num, title: text, url: "", rest: "" };
}

export function parse(md: string): Doc {
  const doc: Doc = { title: "調査レポート", lead: "", preamble: [], sections: [], sourceCount: 0 };
  const lines = md.split(/\r?\n/);
  let cur = doc.preamble;
  let inSources = false;
  let expectLead = false;
  let i = 0;
  const n = lines.length;
  while (i < n) {
    const line = lines[i];
    const s = line.trim();
    if (!s) {
      i++;
      continue;
    }
    if (s.startsWith("<!--")) {
      while (i < n && !lines[i].includes("-->")) i++;
      i++;
      continue;
    }
    if (s.startsWith("```")) {
      const buf: string[] = [];
      i++;
      while (i < n && !lines[i].trim().startsWith("```")) buf.push(lines[i++]);
      i++;
      cur.push({ kind: "code", text: buf.join("\n") });
      expectLead = false;
      continue;
    }
    const heading = s.match(/^(#{1,4})\s+(.*)$/);
    if (heading) {
      const level = heading[1].length;
      const text = heading[2].trim();
      if (level === 1) {
        doc.title = text;
        expectLead = true;
      } else if (level === 2) {
        const section: Section = { id: `s${doc.sections.length + 1}`, title: text, blocks: [] };
        doc.sections.push(section);
        cur = section.blocks;
        inSources = text === SOURCES_HEADING;
        expectLead = false;
      } else {
        cur.push({ kind: "heading", level: level as 3 | 4, text });
        expectLead = false;
      }
      i++;
      continue;
    }
    if (/^(-{3,}|\*{3,})$/.test(s)) {
      cur.push({ kind: "separator" });
      i++;
      continue;
    }
    if (s.startsWith(">")) {
      const buf: string[] = [];
      while (i < n && lines[i].trim().startsWith(">")) buf.push(lines[i++].replace(/^\s*>\s?/, ""));
      cur.push(parseQuote(buf));
      expectLead = false;
      continue;
    }
    if (s.startsWith("|")) {
      const buf: string[] = [];
      while (i < n && lines[i].trim().startsWith("|")) buf.push(lines[i++]);
      cur.push(parseTable(buf));
      expectLead = false;
      continue;
    }
    if (LIST_ITEM.test(line)) {
      const buf: string[] = [];
      while (i < n && lines[i].trim() && (LIST_ITEM.test(lines[i]) || /^[ \t]/.test(lines[i]))) buf.push(lines[i++]);
      if (inSources) {
        // 出典の番号は、字下げのない項目だけを数える（scripts/check_report.py と同じ数え方）
        const items = buf
          .filter((b) => !/^[ \t]/.test(b))
          .map((b) => b.match(LIST_ITEM))
          .filter((m): m is RegExpMatchArray => m !== null)
          .map((m, k) => parseSource(doc.sourceCount + k + 1, m[3]));
        doc.sourceCount += items.length;
        cur.push({ kind: "sources", items });
      } else {
        cur.push({ kind: "list", list: parseList(buf) });
      }
      expectLead = false;
      continue;
    }
    const buf: string[] = [];
    while (i < n && lines[i].trim() && !BLOCK_START.test(lines[i])) buf.push(lines[i++].trim());
    // どの記法にも当たらず、段落の行にもならない行は飛ばす（同じ行を読み続けないため）
    if (!buf.length) buf.push(lines[i++].trim());
    const text = joinLines(buf);
    if (expectLead && !doc.sections.length && !doc.lead) {
      doc.lead = text;
    } else {
      cur.push({ kind: "paragraph", text });
    }
    expectLead = false;
  }
  return doc;
}
