// レポートを描くスクリプトと CSS を作る。
//
//   node build.mjs          skills/research-report/scripts/render.mjs と assets/report.css を書き出す
//   node build.mjs --check  書き出したものが、いまの src と依存パッケージから作ったものと同じかを確かめる
//
// render.mjs は、src/cli.tsx を plain-ui と React ごと1ファイルにまとめたものである。
// スキルを使うときは、これを Node.js で動かすだけで、npm のパッケージを入れなくてよい。
import { execFileSync } from "node:child_process";
import { mkdirSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";
import { build } from "esbuild";

const here = dirname(fileURLToPath(import.meta.url));
const skill = join(here, "..", "skills", "research-report");
const targets = {
  script: join(skill, "scripts", "render.mjs"),
  css: join(skill, "assets", "report.css"),
};
const check = process.argv.includes("--check");

// plain-ui の tokens.css から、書体のパッケージの読み込みと、すべての部品を読ませる @source を除く（src/report.css の説明）
function writeTokens() {
  const src = join(here, "node_modules", "@knk1313", "plain-ui", "tokens", "tokens.css");
  const lines = readFileSync(src, "utf8").split("\n");
  const drop = [/^@import "@fontsource-variable\/noto-sans-jp";$/, /^@source "\.\.\/dist";$/];
  for (const re of drop) {
    if (!lines.some((l) => re.test(l))) {
      throw new Error(`plain-ui の tokens.css に ${re} の行がない。plain-ui の書き方が変わったので、build.mjs を直す`);
    }
  }
  mkdirSync(join(here, "build"), { recursive: true });
  writeFileSync(join(here, "build", "tokens.css"), lines.filter((l) => !drop.some((re) => re.test(l))).join("\n"));
}

const HEADER = "生成したファイル。手で直さない。renderer/ で npm run build を実行して作り直す";

async function buildAll(outDir) {
  writeTokens();
  const script = join(outDir, "render.mjs");
  const css = join(outDir, "report.css");
  await build({
    entryPoints: [join(here, "src", "cli.tsx")],
    outfile: script,
    bundle: true,
    platform: "node",
    format: "esm",
    target: "node18",
    jsx: "automatic",
    minify: true,
    legalComments: "none",
    define: { "process.env.NODE_ENV": '"production"' },
    // React のサーバー向けのコードは CommonJS で、Node.js の組み込みのモジュールを require で読むので、ESM の中で require を使えるようにする
    banner: {
      js: `#!/usr/bin/env node\n// ${HEADER}\nimport { createRequire as __createRequire } from "node:module";\nconst require = __createRequire(import.meta.url);`,
    },
    logLevel: "warning",
  });
  execFileSync(join(here, "node_modules", ".bin", "tailwindcss"), ["-i", join(here, "src", "report.css"), "-o", css, "--minify"], {
    cwd: here,
    stdio: ["ignore", "ignore", "inherit"],
  });
  writeFileSync(css, `/* ${HEADER} */\n` + readFileSync(css, "utf8"));
  return { script, css };
}

if (check) {
  const dir = mkdtempSync(join(tmpdir(), "research-report-build-"));
  try {
    const built = await buildAll(dir);
    const stale = Object.keys(targets).filter((k) => readFileSync(built[k], "utf8") !== readFileSync(targets[k], "utf8"));
    if (stale.length) {
      console.error(`作り直しが要る：${stale.map((k) => targets[k]).join("、")}\nrenderer/ で npm run build を実行し、差分をコミットする`);
      process.exitCode = 1;
    } else {
      console.log("render.mjs と report.css は最新");
    }
  } finally {
    rmSync(dir, { recursive: true, force: true });
  }
} else {
  const built = await buildAll(dirname(targets.script));
  // CSS は assets に置く
  writeFileSync(targets.css, readFileSync(built.css, "utf8"));
  rmSync(built.css);
  console.log(`書き出し：${targets.script}、${targets.css}`);
}
