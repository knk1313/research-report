// 行内の記法を、plain-ui の部品と文字のクラスで描く。
// 前から順に、いちばん早く現れる記法を1つずつ読む。同じ位置で重なるときは、コード、リンク、裸の URL、
// 出典の番号、太字の順に先に読む。コードとリンクの中身は、ほかの記法として読まない。
import { Fragment, type ReactNode } from "react";
import { TextLink } from "@knk1313/plain-ui/components";

const PATTERN = new RegExp(
  [
    "`(?<code>[^`]+)`",
    "\\[(?<linkText>[^\\]]+)\\]\\((?<linkHref>https?://[^)\\s]+|#[^)\\s]+)\\)",
    "(?<url>https?://[^\\s<>）」』、。]+)",
    "〔(?<ref>[^〕]+)〕",
    "\\*\\*(?<bold>.+?)\\*\\*",
  ].join("|"),
  "g",
);
const CITE_NUMS = /^\d+(\s*[、,]\s*\d+)*$/;

function isExternal(href: string): boolean {
  return /^https?:\/\//.test(href);
}

export function Link({ href, children }: { href: string; children: ReactNode }) {
  return (
    <TextLink href={href} external={isExternal(href)}>
      {children}
    </TextLink>
  );
}

/** 出典の番号（〔1〕〔1、3〕）は出典の一覧へのリンクに、それ以外（〔p.5 §3.2〕）は根拠の場所にする */
function Cite({ body }: { body: string }) {
  if (!CITE_NUMS.test(body)) {
    return <span className="text-sm text-muted-foreground">〔{body}〕</span>;
  }
  const nums = body.split(/\s*[、,]\s*/);
  return (
    <span className="text-sm">
      〔
      {nums.map((num, k) => (
        <Fragment key={k}>
          {k > 0 && "、"}
          <TextLink href={`#src-${num}`}>{num}</TextLink>
        </Fragment>
      ))}
      〕
    </span>
  );
}

export function Inline({ text }: { text: string }): ReactNode {
  const out: ReactNode[] = [];
  let last = 0;
  for (const m of text.matchAll(PATTERN)) {
    const g = m.groups ?? {};
    const at = m.index ?? 0;
    if (at > last) out.push(text.slice(last, at));
    const key = out.length;
    if (g.code !== undefined) {
      out.push(
        <code key={key} className="rounded-sm bg-muted px-1 font-mono text-sm">
          {g.code}
        </code>,
      );
    } else if (g.linkText !== undefined) {
      out.push(
        <Link key={key} href={g.linkHref}>
          {g.linkText}
        </Link>,
      );
    } else if (g.url !== undefined) {
      out.push(
        <Link key={key} href={g.url}>
          {g.url}
        </Link>,
      );
    } else if (g.ref !== undefined) {
      out.push(<Cite key={key} body={g.ref} />);
    } else if (g.bold !== undefined) {
      // 強調は太さで表す（色では強調しない）
      out.push(
        <strong key={key} className="font-semibold">
          <Inline text={g.bold} />
        </strong>,
      );
    }
    last = at + m[0].length;
  }
  if (last < text.length) out.push(text.slice(last));
  return <>{out}</>;
}

/** title 要素に使う、記法を取り除いた文字列 */
export function plainText(text: string): string {
  return text
    .replace(/`([^`]+)`/g, "$1")
    .replace(/\[([^\]]+)\]\([^)\s]+\)/g, "$1")
    .replace(/\*\*(.+?)\*\*/g, "$1");
}
