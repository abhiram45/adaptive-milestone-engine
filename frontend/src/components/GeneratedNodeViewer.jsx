import { useMemo, useState } from "react";

export default function GeneratedNodeViewer({ node }) {
  const [activeSlideIndex, setActiveSlideIndex] = useState(0);

  const activeSlide = node.slides?.[activeSlideIndex] || null;

  const matchedNarration = useMemo(() => {
    if (!activeSlide) return null;
    return node.narration_segments?.find(
      (seg) => seg.slide_id === activeSlide.slide_id
    );
  }, [node.narration_segments, activeSlide]);

  const matchedAudio = useMemo(() => {
    if (!matchedNarration) return null;
    return node.audio_segments?.find(
      (seg) => seg.segment_id === matchedNarration.segment_id
    );
  }, [node.audio_segments, matchedNarration]);

  const audioUrl = matchedAudio
    ? `http://127.0.0.1:8000/media/audio/${matchedAudio.audio_path.split("/").pop()}`
    : null;

  return (
    <div className="card">
      <h2>{node.title}</h2>

      <div className="slide-nav">
        {node.slides?.map((slide, idx) => (
          <button
            key={slide.slide_id}
            className={`button ${idx === activeSlideIndex ? "" : "secondary"}`}
            onClick={() => setActiveSlideIndex(idx)}
          >
            Slide {idx + 1}
          </button>
        ))}
      </div>

      {activeSlide && (
        <div className="slide-card">
          <h3>{activeSlide.title}</h3>

          <ul>
            {(activeSlide.bullets || []).map((bullet, idx) => (
              <li key={idx}>{bullet}</li>
            ))}
          </ul>

          {activeSlide.speaker_notes && (
            <div className="muted">
              <strong>Speaker Notes:</strong> {activeSlide.speaker_notes}
            </div>
          )}
        </div>
      )}

      {matchedNarration && (
        <div className="card">
          <h3>Narration</h3>
          <p>{matchedNarration.text}</p>
        </div>
      )}

      {audioUrl && (
        <div className="card">
          <h3>Audio</h3>
          <audio controls src={audioUrl} style={{ width: "100%" }} />
        </div>
      )}
    </div>
  );
}