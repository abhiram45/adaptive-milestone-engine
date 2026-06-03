import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import { getYouTubeManifest, getYouTubeNode } from "../api/youtubeApi";
import YouTubeChunkPlayer from "../components/YouTubeChunkPlayer";
import GeneratedNodeViewer from "../components/GeneratedNodeViewer";

export default function YouTubeCoursePage() {
  const navigate = useNavigate();
  const [nodes, setNodes] = useState([]);
  const [nodeData, setNodeData] = useState({});
  const [activeIndex, setActiveIndex] = useState(0);
  const [loadingNode, setLoadingNode] = useState(false);
  const [error, setError] = useState("");

  useEffect(() => {
    const loadManifest = async () => {
      try {
        const manifest = await getYouTubeManifest();
        setNodes(manifest.nodes);
      } catch (err) {
        setError(
          err?.response?.data?.detail ||
          err.message ||
          "Failed to load YouTube course"
        );
      }
    };

    loadManifest();
  }, []);

  useEffect(() => {
    const loadActiveNode = async () => {
      if (!nodes.length) return;
      const nodeId = nodes[activeIndex].node_id;
      if (nodeData[nodeId]) return;

      setLoadingNode(true);
      try {
        const node = await getYouTubeNode(nodeId);
        setNodeData((prev) => ({ ...prev, [nodeId]: node }));
      } catch (err) {
        setError("Failed to load node content");
      } finally {
        setLoadingNode(false);
      }
    };

    loadActiveNode();
  }, [activeIndex, nodes]);

  if (error) {
    return (
      <div className="page">
        <div className="error">{error}</div>
      </div>
    );
  }

  if (!nodes.length) {
    return <div className="page">Loading YouTube course...</div>;
  }

  const currentNodeMeta = nodes[activeIndex];
  const currentNode = nodeData[currentNodeMeta.node_id];
  const isLastNode = activeIndex === nodes.length - 1;

  const handleSelectNode = (index) => {
    setActiveIndex(index);
    window.scrollTo({ top: 0, behavior: "smooth" });
  };

  const handlePrev = () => {
    if (activeIndex > 0) {
      handleSelectNode(activeIndex - 1);
    }
  };

  const handleNext = () => {
    if (!isLastNode) {
      handleSelectNode(activeIndex + 1);
    } else {
      navigate("/quiz/post");
    }
  };

  return (
    <div className="page" style={{ maxWidth: "1200px", margin: "0 auto", padding: "1.5rem" }}>
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: "2rem", borderBottom: "1px solid rgba(255,255,255,0.06)", paddingBottom: "1rem" }}>
        <div>
          <h1 style={{ fontSize: "2rem", fontWeight: "800", margin: 0, background: "linear-gradient(to right, #3b82f6, #60a5fa)", WebkitBackgroundClip: "text", WebkitTextFillColor: "transparent" }}>
            YouTube Adaptive Course
          </h1>
          <p style={{ color: "#94a3b8", margin: "0.25rem 0 0 0", fontSize: "0.95rem" }}>
            Select a concept from the curriculum panel to start studying.
          </p>
        </div>
        <button 
          className="button" 
          onClick={() => navigate("/quiz/post")}
          style={{
            background: "linear-gradient(135deg, #10b981, #059669)",
            color: "#ffffff",
            border: "none",
            fontWeight: "800",
            padding: "0.75rem 1.25rem",
            borderRadius: "10px",
            boxShadow: "0 4px 12px rgba(16, 185, 129, 0.2)",
            cursor: "pointer"
          }}
        >
          Skip to Post Quiz 🚀
        </button>
      </div>

      <div style={{ display: "flex", gap: "2rem", flexWrap: "wrap", alignItems: "flex-start" }}>
        
        <div style={{ 
          flex: "1 1 320px", 
          maxWidth: "380px", 
          background: "rgba(15,23,42,0.3)", 
          border: "1px solid rgba(255,255,255,0.06)", 
          borderRadius: "16px", 
          padding: "1.25rem",
          boxShadow: "0 4px 20px rgba(0,0,0,0.15)"
        }}>
          <h3 style={{ fontSize: "1.1rem", color: "#f8fafc", margin: "0 0 1rem 0", fontWeight: "bold", display: "flex", justifyContent: "space-between", alignItems: "center" }}>
            <span>Curriculum Outline</span>
            <span style={{ fontSize: "0.8rem", color: "#3b82f6", background: "rgba(59, 130, 246, 0.1)", padding: "0.2rem 0.5rem", borderRadius: "4px" }}>
              {activeIndex + 1}/{nodes.length} Concepts
            </span>
          </h3>

          <div style={{ display: "flex", flexDirection: "column", gap: "0.75rem" }}>
            {nodes.map((n, idx) => {
              const isActive = idx === activeIndex;
              const isFallback = n.source_type === "slides_fallback";
              
              return (
                <div
                  key={n.node_id}
                  onClick={() => handleSelectNode(idx)}
                  style={{
                    padding: "1rem",
                    borderRadius: "12px",
                    background: isActive ? "rgba(59, 130, 246, 0.15)" : "rgba(255,255,255,0.02)",
                    border: isActive ? "1px solid #3b82f6" : "1px solid rgba(255,255,255,0.04)",
                    cursor: "pointer",
                    transition: "all 0.25s ease",
                    display: "flex",
                    alignItems: "flex-start",
                    gap: "0.75rem"
                  }}
                >
                  <span style={{ 
                    fontSize: "1.2rem", 
                    lineHeight: "1", 
                    marginTop: "0.1rem",
                    color: isActive ? "#3b82f6" : "#64748b" 
                  }}>
                    {isFallback ? "📝" : "🎥"}
                  </span>
                  
                  <div style={{ flexGrow: 1, minWidth: 0 }}>
                    <div style={{ 
                      fontSize: "0.92rem", 
                      fontWeight: isActive ? "bold" : "500", 
                      color: isActive ? "#f8fafc" : "#cbd5e1",
                      whiteSpace: "nowrap",
                      overflow: "hidden",
                      textOverflow: "ellipsis"
                    }}>
                      {n.node_title}
                    </div>
                  </div>
                </div>
              );
            })}
          </div>
        </div>

        <div style={{ flex: "2 1 600px", minWidth: 0 }}>
          <div className="card" style={{ 
            padding: "2rem", 
            borderRadius: "16px", 
            background: "rgba(15,23,42,0.4)", 
            border: "1px solid rgba(255,255,255,0.06)", 
            backdropFilter: "blur(12px)", 
            boxShadow: "0 10px 30px rgba(0,0,0,0.3)", 
            marginBottom: "1.5rem" 
          }}>
            {loadingNode || !currentNode ? (
              <div style={{ padding: "4rem", textAlign: "center", color: "#94a3b8" }}>Loading content...</div>
            ) : (
              <>
                <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between", borderBottom: "1px solid rgba(255,255,255,0.08)", paddingBottom: "1rem", marginBottom: "1.5rem" }}>
                  <span style={{ textTransform: "uppercase", fontSize: "0.75rem", letterSpacing: "1.5px", color: "#3b82f6", fontWeight: "bold" }}>
                    Active Concept {activeIndex + 1} of {nodes.length}
                  </span>
                </div>
                
                <h2 style={{ fontSize: "1.8rem", color: "#f8fafc", marginBottom: "1.5rem", fontWeight: "800" }}>
                  {currentNode.node_title}
                </h2>

                {currentNode.source_type === "slides_fallback" ? (
                  <div style={{ marginTop: "1rem" }}>
                    <div style={{ marginBottom: "1.5rem", display: "inline-block", padding: "0.4rem 0.8rem", borderRadius: "6px", backgroundColor: "rgba(180, 83, 9, 0.15)", color: "#fef3c7", fontSize: "0.85rem", fontWeight: "bold", border: "1px solid rgba(217, 119, 6, 0.3)" }}>
                      ⚠️ AI Fallback Slides
                    </div>
                    <GeneratedNodeViewer node={currentNode} />
                  </div>
                ) : (
                  <YouTubeChunkPlayer
                    videoId={currentNode.video_id}
                    chunks={currentNode.chunks}
                  />
                )}
              </>
            )}
          </div>

          <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", gap: "1rem" }}>
            <button 
              className="button" 
              onClick={handlePrev}
              disabled={activeIndex === 0}
              style={{ 
                flex: 1, 
                background: activeIndex === 0 ? "rgba(255,255,255,0.01)" : "rgba(255,255,255,0.04)", 
                color: activeIndex === 0 ? "#475569" : "#cbd5e1",
                padding: "0.85rem 1.25rem",
                borderRadius: "10px",
                cursor: activeIndex === 0 ? "not-allowed" : "pointer"
              }}
            >
              ⬅️ Previous Concept
            </button>

            <button 
              className="button" 
              onClick={handleNext}
              style={{ 
                flex: 1.2, 
                background: isLastNode 
                  ? "linear-gradient(135deg, #10b981, #059669)" 
                  : "linear-gradient(135deg, #3b82f6, #1d4ed8)",
                color: "#ffffff",
                padding: "0.85rem 1.25rem",
                borderRadius: "10px",
                cursor: "pointer"
              }}
            >
              {isLastNode ? "Proceed to Post-Quiz 🚀" : "Next Concept ➡️"}
            </button>
          </div>
        </div>
      </div>
    </div>
  );
}