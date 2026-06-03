import YouTubeChunkCard from "./YouTubeChunkCard";

export default function YouTubeChunkPlayer({ videoId, chunks }) {
  if (!chunks || !chunks.length) {
    return <div className="muted">No video chunks available for this concept.</div>;
  }

  return (
    <div>
      <div className="muted" style={{ marginBottom: "1rem", fontSize: "0.85rem", color: "#64748b" }}>
        Video ID: <strong>{videoId}</strong>
      </div>
      <div className="chunk-grid" style={{
        display: "grid",
        gridTemplateColumns: "repeat(auto-fill, minmax(320px, 1fr))",
        gap: "1.5rem"
      }}>
        {chunks.map((chunk) => (
          <YouTubeChunkCard
            key={chunk.topic_id}
            videoId={videoId}
            chunk={chunk}
          />
        ))}
      </div>
    </div>
  );
}