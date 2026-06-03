export default function BranchSelector({ onSelect, loading }) {
  return (
    <div className="branch-grid">
      <div className="card">
        <h2>Generated Branch</h2>
        <p>Use AI-generated slides, narration, audio, and subtitles.</p>
        <button className="button" onClick={() => onSelect("generated")} disabled={loading}>
          Choose Generated
        </button>
      </div>

      <div className="card">
        <h2>YouTube Branch</h2>
        <p>Use selected YouTube videos, transcript chunking, and topic segmentation.</p>
        <button className="button" onClick={() => onSelect("youtube")} disabled={loading}>
          Choose YouTube
        </button>
      </div>
    </div>
  );
}