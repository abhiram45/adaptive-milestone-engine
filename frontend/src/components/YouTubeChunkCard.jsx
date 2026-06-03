import { useEffect, useRef, useState } from "react";

function formatTime(seconds) {
  const safe = Math.max(0, Math.floor(seconds || 0));
  const mins = Math.floor(safe / 60);
  const secs = safe % 60;
  return `${mins}:${secs.toString().padStart(2, "0")}`;
}

export default function YouTubeChunkCard({ videoId, chunk }) {
  const { topic_id, title, start, end } = chunk;
  const duration = Math.max(0, end - start);

  const playerRef = useRef(null);
  const intervalRef = useRef(null);
  const containerIdRef = useRef(
    `yt-chunk-${videoId}-${topic_id}-${Math.random().toString(36).slice(2, 8)}`
  );
  const instanceIdRef = useRef(
    `instance-${videoId}-${topic_id}-${Math.random().toString(36).slice(2, 8)}`
  );

  const [ready, setReady] = useState(false);
  const [isPlaying, setIsPlaying] = useState(false);
  const [localTime, setLocalTime] = useState(0);

  useEffect(() => {
    const createPlayer = () => {
      if (!window.YT || !window.YT.Player) return;

      playerRef.current = new window.YT.Player(containerIdRef.current, {
        height: "220",
        width: "390",
        videoId,
        playerVars: {
          autoplay: 0,
          controls: 0,
          disablekb: 1,
          modestbranding: 1,
          rel: 0,
          fs: 0,
          playsinline: 1,
        },
        events: {
          onReady: (event) => {
            setReady(true);
            try {
              event.target.seekTo(start, true);
              event.target.pauseVideo();
            } catch (_) {}
          },
          onStateChange: (event) => {
            if (!window.YT || !window.YT.PlayerState) return;

            const state = window.YT.PlayerState;
            if (event.data === state.PLAYING) setIsPlaying(true);
            if (event.data === state.PAUSED || event.data === state.ENDED) {
              setIsPlaying(false);
            }
          },
        },
      });
    };

    if (window.YT && window.YT.Player) {
      createPlayer();
    } else {
      const existing = document.querySelector(
        'script[src="https://www.youtube.com/iframe_api"]'
      );

      if (!existing) {
        const tag = document.createElement("script");
        tag.src = "https://www.youtube.com/iframe_api";
        document.body.appendChild(tag);
      }

      const prev = window.onYouTubeIframeAPIReady;
      window.onYouTubeIframeAPIReady = () => {
        if (typeof prev === "function") prev();
        createPlayer();
      };
    }

    return () => {
      if (intervalRef.current) clearInterval(intervalRef.current);
      if (playerRef.current && playerRef.current.destroy) {
        playerRef.current.destroy();
      }
    };
  }, [videoId, start]);

  useEffect(() => {
    const handleExternalChunkPlay = (event) => {
      const sourceInstanceId = event.detail?.instanceId;
      if (sourceInstanceId === instanceIdRef.current) return;

      if (playerRef.current && playerRef.current.pauseVideo) {
        try {
          playerRef.current.pauseVideo();
        } catch (_) {}
      }

      stopMonitor();
      setIsPlaying(false);
    };

    window.addEventListener("ace-play-chunk", handleExternalChunkPlay);

    return () => {
      window.removeEventListener("ace-play-chunk", handleExternalChunkPlay);
    };
  }, []);

  const stopMonitor = () => {
    if (intervalRef.current) {
      clearInterval(intervalRef.current);
      intervalRef.current = null;
    }
  };

  const startMonitor = () => {
    stopMonitor();

    intervalRef.current = setInterval(() => {
      if (!playerRef.current || !playerRef.current.getCurrentTime) return;

      const currentVideoTime = playerRef.current.getCurrentTime();

      if (currentVideoTime < start) {
        playerRef.current.seekTo(start, true);
        setLocalTime(0);
        return;
      }

      const local = Math.max(0, currentVideoTime - start);
      setLocalTime(Math.min(local, duration));

      if (currentVideoTime >= end) {
        playerRef.current.pauseVideo();
        setLocalTime(duration);
        stopMonitor();
      }
    }, 150);
  };

  const broadcastChunkPlay = () => {
    window.dispatchEvent(
      new CustomEvent("ace-play-chunk", {
        detail: {
          instanceId: instanceIdRef.current,
        },
      })
    );
  };

  const playChunk = () => {
    if (!playerRef.current) return;

    broadcastChunkPlay();

    setLocalTime(0);
    playerRef.current.seekTo(start, true);
    playerRef.current.playVideo();
    startMonitor();
  };

  const pauseChunk = () => {
    if (!playerRef.current) return;
    playerRef.current.pauseVideo();
    stopMonitor();
  };

  const resumeChunk = () => {
    if (!playerRef.current) return;

    broadcastChunkPlay();

    const currentVideoTime = playerRef.current.getCurrentTime();

    if (currentVideoTime < start || currentVideoTime >= end) {
      setLocalTime(0);
      playerRef.current.seekTo(start, true);
    }

    playerRef.current.playVideo();
    startMonitor();
  };

  const replayChunk = () => {
    if (!playerRef.current) return;

    broadcastChunkPlay();

    setLocalTime(0);
    playerRef.current.seekTo(start, true);
    playerRef.current.playVideo();
    startMonitor();
  };

  const progressPct =
    duration > 0 ? Math.min(100, (localTime / duration) * 100) : 0;

  return (
    <div className="chunk-card">
      <div className="chunk-card-header">
        <div>
          <h4>{title}</h4>
          <div className="muted">Chunk duration: {formatTime(duration)}</div>
        </div>
        <div className="muted">
          {formatTime(localTime)} / {formatTime(duration)}
        </div>
      </div>

      <div className="chunk-player-wrap">
        <div id={containerIdRef.current}></div>
      </div>

      <div className="chunk-progress">
        <div
          className="chunk-progress-bar"
          style={{ width: `${progressPct}%` }}
        />
      </div>

      <div className="chunk-controls">
        <button className="button" onClick={playChunk} disabled={!ready}>
          Play
        </button>

        {isPlaying ? (
          <button className="button secondary" onClick={pauseChunk} disabled={!ready}>
            Pause
          </button>
        ) : (
          <button className="button secondary" onClick={resumeChunk} disabled={!ready}>
            Resume
          </button>
        )}

        <button className="button secondary" onClick={replayChunk} disabled={!ready}>
          Replay
        </button>
      </div>
    </div>
  );
}