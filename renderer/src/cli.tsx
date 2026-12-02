// 調査レポートの原稿（Markdown）を、plain-ui の部品で組んだ1ファイルの HTML にする。
//
// 使い方:
//   node render.mjs <report.md> <出力.html> [--date YYYY-MM-DD]
//
// このファイルは build.mjs で、plain-ui と React ごと skills/research-report/scripts/render.mjs の1ファイルにまとめる。
// スキルを使うときは Node.js だけで動き、npm のパッケージを入れなくてよい。
// CSS（assets/report.css）とページの外枠（assets/page.html）は、render.mjs から見た ../assets から読む。
import { existsSync, readFileSync, writeFileSync } from "node:fs";
import { renderToStaticMarkup } from "react-dom/server";
import { plainText } from "./inline.js";
import { parse } from "./parse.js";
import { Report } from "./Report.js";

const ASSETS = new URL("../assets/", import.meta.url);

function escapeHtml(text: string): string {
  return text.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
}

function today(): string {
  const d = new Date();
  const pad = (n: number) => String(n).padStart(2, "0");
  return `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())}`;
}

function renderPage(md: string, date: string): { html: string; sections: number; sources: number } {
  const doc = parse(md);
  const body = renderToStaticMarkup(<Report doc={doc} date={date} />);
  const page = readFileSync(new URL("page.html", ASSETS), "utf8");
  const css = readFileSync(new URL("report.css", ASSETS), "utf8");
  // 置き換える文字列の $ を、置き換えのパターンとして読ませないため、関数で渡す
  const html = page
    .replace("{{TITLE}}", () => escapeHtml(plainText(doc.title)))
    .replace("{{CSS}}", () => css)
    .replace("{{BODY}}", () => body);
  return { html, sections: doc.sections.length, sources: doc.sourceCount };
}

function main(argv: string[]): number {
  const args = [...argv];
  let date = today();
  const at = args.indexOf("--date");
  if (at >= 0) {
    date = args[at + 1] ?? "";
    args.splice(at, 2);
  }
  if (args.length !== 2 || !/^\d{4}-\d{2}-\d{2}$/.test(date)) {
    console.error("使い方: node render.mjs <report.md> <出力.html> [--date YYYY-MM-DD]");
    return 2;
  }
  const [src, dst] = args;
  if (!existsSync(src)) {
    console.error(`見つからない：${src}`);
    return 2;
  }
  const { html, sections, sources } = renderPage(readFileSync(src, "utf8"), date);
  writeFileSync(dst, html, "utf8");
  console.log(`書き出し：${dst}（節 ${sections}個、出典 ${sources}件）`);
  return 0;
}

process.exitCode = main(process.argv.slice(2));
