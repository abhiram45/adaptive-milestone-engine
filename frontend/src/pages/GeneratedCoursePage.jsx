import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import { getGeneratedManifest, getGeneratedNode } from "../api/generatedApi";
import GeneratedNodeViewer from "../components/GeneratedNodeViewer";

let isFetching = false;

export default function GeneratedCoursePage() {
  const navigate = useNavigate();
  const [nodes, setNodes] = useState([]);
  const [activeIndex, setActiveIndex] = useState(0);
  const [error, setError] = useState("");

  useEffect(() => {
    const loadNodes = async () => {
      if (isFetching) return;
      isFetching = true;
      try {
        const manifest = await getGeneratedManifest();

        const results = [];
        for (const nodeMeta of manifest.nodes) {
          const node = await getGeneratedNode(nodeMeta.node_id);
          results.push(node);
        }

        setNodes(results);
      } catch (err) {
        setError(
          err?.response?.data?.detail ||
            err.message ||
            "Failed to load generated course"
        );
      } finally {
        isFetching = false;
      }
    };

    loadNodes();
  }, []);

  if (error) {
    return (
      <div className="page">
        <div className="error">{error}</div>
      </div>
    );
  }

  if (!nodes.length) {
    return <div className="page">Loading generated course...</div>;
  }

  const currentNode = nodes[activeIndex];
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
          <h1 style={{ fontSize: "2rem", fontWeight: "800", margin: 0, background: "linear-gradient(to right, #10b981, #34d399)", WebkitBackgroundClip: "text", WebkitTextFillColor: "transparent" }}>
            Generative Study Course
          </h1>
          <p style={{ color: "#94a3b8", margin: "0.25rem 0 0 0", fontSize: "0.95rem" }}>
            Select a concept from the curriculum outline panel to start learning.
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

      {/* Two-Column Grid Layout */}
      <div style={{ display: "flex", gap: "2rem", flexWrap: "wrap", alignItems: "flex-start" }}>
        
        {/* Left Column: Playlist/Curriculum Sidebar */}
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
            <span style={{ fontSize: "0.8rem", color: "#10b981", background: "rgba(16, 185, 129, 0.1)", padding: "0.2rem 0.5rem", borderRadius: "4px" }}>
              {activeIndex + 1}/{nodes.length} Concepts
            </span>
          </h3>

          <div style={{ display: "flex", flexDirection: "column", gap: "0.75rem" }}>
            {nodes.map((n, idx) => {
              const isActive = idx === activeIndex;
              
              return (
                <div
                  key={n.node_id}
                  onClick={() => handleSelectNode(idx)}
                  style={{
                    padding: "1rem",
                    borderRadius: "12px",
                    background: isActive ? "rgba(16, 185, 129, 0.15)" : "rgba(255,255,255,0.02)",
                    border: isActive ? "1px solid #10b981" : "1px solid rgba(255,255,255,0.04)",
                    cursor: "pointer",
                    transition: "all 0.25s ease",
                    display: "flex",
                    alignItems: "flex-start",
                    gap: "0.75rem"
                  }}
                  onMouseEnter={(e) => {
                    if (!isActive) {
                      e.currentTarget.style.background = "rgba(255,255,255,0.06)";
                      e.currentTarget.style.borderColor = "rgba(255,255,255,0.1)";
                    }
                  }}
                  onMouseLeave={(e) => {
                    if (!isActive) {
                      e.currentTarget.style.background = "rgba(255,255,255,0.02)";
                      e.currentTarget.style.borderColor = "rgba(255,255,255,0.04)";
                    }
                  }}
                >
                  <span style={{ 
                    fontSize: "1.2rem", 
                    lineHeight: "1", 
                    marginTop: "0.1rem",
                    color: isActive ? "#10b981" : "#64748b" 
                  }}>
                    📝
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
                      {n.title}
                    </div>
                    <div style={{ fontSize: "0.78rem", color: "#64748b", marginTop: "0.2rem" }}>
                      AI Generated Interactive Lesson
                    </div>
                  </div>
                </div>
              );
            })}
          </div>
        </div>

        {/* Right Column: Main Active Viewer Panel */}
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
            <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between", borderBottom: "1px solid rgba(255,255,255,0.08)", paddingBottom: "1rem", marginBottom: "1.5rem" }}>
              <span style={{ textTransform: "uppercase", fontSize: "0.75rem", letterSpacing: "1.5px", color: "#10b981", fontWeight: "bold" }}>
                Active Concept {activeIndex + 1} of {nodes.length}
              </span>
              <span style={{ fontSize: "0.85rem", color: "#94a3b8", background: "rgba(255,255,255,0.04)", padding: "0.25rem 0.6rem", borderRadius: "20px" }}>
                ID: {currentNode.node_id}
              </span>
            </div>

            <GeneratedNodeViewer node={currentNode} />
          </div>

          {/* Quick Concept Back/Forth navigation buttons at the bottom of panel */}
          <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", gap: "1rem" }}>
            <button 
              className="button" 
              onClick={handlePrev}
              disabled={activeIndex === 0}
              style={{ 
                flex: 1, 
                background: activeIndex === 0 ? "rgba(255,255,255,0.01)" : "rgba(255,255,255,0.04)", 
                color: activeIndex === 0 ? "#475569" : "#cbd5e1",
                border: activeIndex === 0 ? "1px solid rgba(255,255,255,0.01)" : "1px solid rgba(255,255,255,0.06)",
                cursor: activeIndex === 0 ? "not-allowed" : "pointer",
                padding: "0.85rem 1.25rem",
                fontSize: "0.95rem",
                fontWeight: "bold",
                borderRadius: "10px",
                transition: "all 0.25s"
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
                  : "linear-gradient(135deg, #10b981, #059669)",
                color: "#ffffff",
                border: "none",
                boxShadow: isLastNode 
                  ? "0 4px 15px rgba(16, 185, 129, 0.2)" 
                  : "0 4px 15px rgba(16, 185, 129, 0.2)",
                padding: "0.85rem 1.25rem",
                fontSize: "0.95rem",
                fontWeight: "800",
                borderRadius: "10px",
                cursor: "pointer",
                transition: "all 0.25s"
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