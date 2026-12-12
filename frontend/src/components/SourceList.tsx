import Badge from "./Badge";
import type { Source } from "../types";

export default function SourceList({ sources }: { sources: Source[] }) {
  if (!sources || sources.length === 0) {
    return <div className="empty">No sources captured for this campaign.</div>;
  }
  return (
    <div className="source-list">
      {sources.map((source) => {
        const verified = source.kind === "verified";
        return (
          <div className="source" key={`${source.url}-${source.title}`}>
            <div className="spread">
              <a className="link" href={source.url} target="_blank" rel="noreferrer">
                {source.title || source.url}
              </a>
              <Badge tone={verified ? "verified" : "simulated"}>
                {verified ? "Verified fetch" : "Hypothesis / simulated"}
              </Badge>
            </div>
            {source.excerpt && <p>{source.excerpt}</p>}
            <div className="event-meta">
              {source.url}
              {source.fetched_at ? ` · fetched ${new Date(source.fetched_at).toLocaleString()}` : ""}
            </div>
          </div>
        );
      })}
    </div>
  );
}
