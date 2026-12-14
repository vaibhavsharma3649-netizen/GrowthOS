import type { ReactNode } from "react";

function renderInline(text: string): ReactNode[] {
  const tokens = text.split(/(\*\*[^*]+\*\*|`[^`]+`)/g);
  return tokens.map((token, idx) => {
    if (token.startsWith("**") && token.endsWith("**") && token.length > 4) {
      return (
        <strong key={idx} style={{ fontWeight: 600, color: "inherit" }}>
          {token.slice(2, -2)}
        </strong>
      );
    }
    if (token.startsWith("`") && token.endsWith("`") && token.length > 2) {
      return (
        <code
          key={idx}
          style={{
            fontFamily: '"Space Mono", ui-monospace, monospace',
            fontSize: "0.9em",
            padding: "1px 5px",
            borderRadius: 4,
            background: "rgba(13, 110, 78, 0.08)",
            color: "#0A4E37",
          }}
        >
          {token.slice(1, -1)}
        </code>
      );
    }
    return token;
  });
}

export default function FormattedMessage({ content }: { content: string }) {
  const imageMatch = content.match(/\/media\/[^\s]+\.(?:png|jpe?g|svg|webp)/i);
  const cleaned = content
    .replace(/^(?:Generated ad visual|Simulated SVG creative):\s*\/media\/\S+\s*$/gim, "")
    .trim();

  const lines = cleaned.split(/\r?\n/);
  const blocks: ReactNode[] = [];
  let listItems: string[] = [];

  function flushList(keyBase: string) {
    if (listItems.length === 0) return;
    blocks.push(
      <ul
        key={`ul-${keyBase}`}
        style={{
          margin: "4px 0",
          paddingLeft: 18,
          display: "grid",
          gap: 4,
        }}
      >
        {listItems.map((item, i) => (
          <li key={i} style={{ lineHeight: 1.55 }}>
            {renderInline(item)}
          </li>
        ))}
      </ul>,
    );
    listItems = [];
  }

  lines.forEach((rawLine, idx) => {
    const line = rawLine.trim();
    if (!line) {
      flushList(String(idx));
      return;
    }
    if (/^[-*•]\s+/.test(line)) {
      listItems.push(line.replace(/^[-*•]\s+/, ""));
      return;
    }
    if (/^\d+\.\s+/.test(line)) {
      listItems.push(line.replace(/^\d+\.\s+/, ""));
      return;
    }
    flushList(String(idx));
    if (/^#{1,3}\s+/.test(line)) {
      blocks.push(
        <div
          key={`h-${idx}`}
          style={{
            fontWeight: 650,
            fontSize: "1.02em",
            marginTop: blocks.length ? 6 : 0,
            color: "inherit",
          }}
        >
          {renderInline(line.replace(/^#{1,3}\s+/, ""))}
        </div>,
      );
      return;
    }
    blocks.push(
      <p key={`p-${idx}`} style={{ margin: 0, lineHeight: 1.6 }}>
        {renderInline(line)}
      </p>,
    );
  });
  flushList("end");

  return (
    <div style={{ display: "grid", gap: 8 }}>
      {blocks}
      {imageMatch && (
        <div style={{ marginTop: 4 }}>
          <img
            src={imageMatch[0]}
            alt="Generated ad visual"
            style={{
              width: "100%",
              maxWidth: 420,
              borderRadius: 8,
              border: "1px solid var(--border, #E2DFD7)",
              display: "block",
            }}
          />
        </div>
      )}
    </div>
  );
}
