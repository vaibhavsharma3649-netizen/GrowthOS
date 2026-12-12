export default function ScoreBar({ score }: { score: number }) {
  const value = Math.max(0, Math.min(100, score));
  return (
    <div className="scorebar">
      <div className="scorebar-track">
        <div className="scorebar-fill" style={{ width: `${value}%` }} />
      </div>
      <div className="scorebar-label">
        <span>Score</span>
        <strong>{value}</strong>
      </div>
    </div>
  );
}
