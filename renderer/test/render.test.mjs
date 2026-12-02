// skills/research-report/scripts/render.mjs（npm run build で作ったもの）の動作を確かめる。
// 調査の題材は架空のもの（tests/fixtures/）を使う。
// 実行：renderer/ で npm run build のあと npm test
import assert from "node:assert/strict";
import { execFileSync } from "node:child_process";
import { mkdtempSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { describe, test } from "node:test";

const root = new URL("../../", import.meta.url).pathname;
const skill = join(root, "skills", "research-report");
const script = join(skill, "scripts", "render.mjs");
const fixtures = join(root, "tests", "fixtures");

function render(md) {
  const dir = mkdtempSync(join(tmpdir(), "render-test-"));
  try {
    const src = join(dir, "r.md");
    const out = join(dir, "r.html");
    writeFileSync(src, md);
    execFileSync(process.execPath, [script, src, out, "--date", "2026-12-02"], { stdio: "pipe" });
    return readFileSync(out, "utf8");
  } finally {
    rmSync(dir, { recursive: true, force: true });
  }
}

/** Tailwind が CSS に書くセレクターの形（記号の前に \ を付ける） */
function selector(cls) {
  return "." + cls.replace(/([^a-zA-Z0-9_-])/g, "\\$1");
}

const page = render(readFileSync(join(fixtures, "report.md"), "utf8"));

describe("見本の原稿", () => {
  test("置き換えの印が残らない", () => {
    assert.ok(!page.includes("{{"));
  });

  test("題、リード文、作成日と出典の数", () => {
    assert.ok(page.includes("<title>さくら市のコミュニティバスは、利用者を増やせているか</title>"));
    assert.ok(page.includes('<h1 class="text-2xl font-semibold leading-normal">'));
    assert.ok(page.includes('text-muted-foreground">架空のさくら市'));
    assert.ok(page.includes("作成日：2026-12-02　出典：3件"));
  });

  test("節が4個以上なら目次を付ける", () => {
    assert.ok(page.includes('aria-label="目次"'));
    const short = render("# 題\n\n## 結論\n\n- a\n\n## 出典\n\n1. [x](https://example.com/)\n");
    assert.ok(!short.includes('aria-label="目次"'));
  });

  test("本文の出典の番号から、出典の一覧へ飛べる", () => {
    const targets = new Set([...page.matchAll(/href="#(src-\d+)"/g)].map((m) => m[1]));
    const ids = new Set([...page.matchAll(/id="(src-\d+)"/g)].map((m) => m[1]));
    assert.deepEqual([...targets].sort(), ["src-1", "src-2", "src-3"]);
    assert.deepEqual([...ids].sort(), [...targets].sort());
  });

  test("出典は新しいタブで開くリンクにし、サイトの名前を添える", () => {
    assert.match(page, /target="_blank" rel="noopener noreferrer" href="https:\/\/example\.com\/sakura\/plan\.pdf"/);
    assert.ok(page.includes('<span class="sr-only">（新しいタブで開く）</span>'));
    assert.ok(page.includes("さくら市、2026年3月（2026年12月1日に参照）"));
  });

  test("数値の列は右寄せにする", () => {
    assert.ok(page.includes('text-muted-foreground text-right">利用者</th>'));
    assert.ok(page.includes('text-muted-foreground text-left">年度</th>'));
    assert.ok(page.includes('tabular-nums">120,000人</td>'));
  });

  test("GitHub のアラートは Banner にする", () => {
    assert.ok(page.includes('class="flex items-start gap-2 text-sm leading-relaxed rounded-md p-4 bg-info-surface text-info-surface-foreground" role="status"'));
    assert.ok(page.includes("bg-warning-surface"));
    assert.ok(render("# 題\n\n> [!CAUTION]\n> 危ない\n").includes('role="alert"'));
  });

  test("原文の引用は、Card の中に Badge と文を置く", () => {
    assert.ok(page.includes('rounded-lg border bg-card p-4 text-card-foreground"><figure'));
    assert.ok(page.includes(">原文</span>"));
  });

  test("2段の箇条書き", () => {
    assert.match(page, /<li>西部：.*?<ul class="max-w-prose[^"]*list-disc/);
  });

  test("色は plain-ui の変数で、ライトとダークがある", () => {
    assert.ok(page.includes("--background:"));
    assert.match(page, /@media \(prefers-color-scheme: ?dark\)/);
    assert.match(page, /:root\[data-theme=["']?dark["']?\]/);
    assert.ok(page.includes('<body class="bg-background font-sans text-foreground">'));
  });
});

describe("CSS", () => {
  test("HTML に出たクラスは、すべて CSS に定義がある", () => {
    const css = readFileSync(join(skill, "assets", "report.css"), "utf8");
    const extra = render(
      "# 題\n\n" +
        ["NOTE", "TIP", "IMPORTANT", "WARNING", "CAUTION"].map((k) => `> [!${k}]\n> x\n\n`).join("") +
        "> 補足：x\n\n> 論文外の補足：x\n\n> 原文：\"x\"\n\n`code`\n\n```\nblock\n```\n\n---\n\n#### 小\n\n本文〔p.5〕\n",
    );
    const classes = new Set();
    for (const html of [page, extra]) {
      for (const m of html.matchAll(/class="([^"]+)"/g)) m[1].split(/\s+/).forEach((c) => classes.add(c));
    }
    // lucide の付ける lucide-* は、アイコンを見分けるための名前で、見た目のクラスではない
    const missing = [...classes].filter((c) => !c.startsWith("lucide") && !css.includes(selector(c))).sort();
    assert.deepEqual(missing, []);
  });

  test("書体のパッケージのファイルを読みに行かない", () => {
    const css = readFileSync(join(skill, "assets", "report.css"), "utf8");
    assert.ok(!css.includes("@fontsource"));
    assert.ok(!/url\(\.\/files\//.test(css));
  });
});

describe("行内の記法", () => {
  test("HTML のタグは文字として出す", () => {
    const html = render("# <script>x</script>\n\n本文に<b>タグ</b>と a&b\n");
    assert.ok(!html.includes("<script>x"));
    assert.ok(html.includes("&lt;b&gt;タグ&lt;/b&gt;"));
    assert.ok(html.includes("a&amp;b"));
  });

  test("URL の & は1回だけ文字参照にする", () => {
    assert.ok(render("# 題\n\n[x](https://example.com/?a=1&b=2)\n").includes('href="https://example.com/?a=1&amp;b=2"'));
  });

  test("根拠の場所", () => {
    assert.ok(render("# 題\n\n本文〔p.5 §3.2〕\n").includes('<span class="text-sm text-muted-foreground">〔p.5 §3.2〕</span>'));
  });

  test("コードの中は、ほかの記法として読まない", () => {
    const html = render("# 題\n\n`**a** [b](https://x.example/)` と **c**\n");
    assert.ok(html.includes(">**a** [b](https://x.example/)</code>"));
    assert.ok(html.includes('<strong class="font-semibold">c</strong>'));
  });

  test("置き換えの $ を、そのまま出す", () => {
    assert.ok(render("# 題\n\n料金は $& と $1 です\n").includes("料金は $&amp; と $1 です"));
  });
});

describe("コマンド", () => {
  test("引数が足りないと終了コード2", () => {
    assert.throws(() => execFileSync(process.execPath, [script], { stdio: "pipe" }), (e) => e.status === 2);
  });

  test("原稿がないと終了コード2", () => {
    assert.throws(
      () => execFileSync(process.execPath, [script, "/nonexistent.md", "/tmp/x.html"], { stdio: "pipe" }),
      (e) => e.status === 2,
    );
  });
});
