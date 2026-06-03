import { useMemo } from "react";
import ReactFlow, {
  Background,
  Controls,
  MarkerType,
} from "reactflow";
import "reactflow/dist/style.css";

function buildLayout(nodes, edges) {
  const xGap = 260;
  const yGap = 120;

  const positionedNodes = nodes.map((node, index) => ({
    id: node.id,
    position: {
      x: (index % 3) * xGap,
      y: Math.floor(index / 3) * yGap,
    },
    data: {
      label: `${node.id}: ${node.title}`,
      goal: node.one_line_goal,
      // difficulty: node.difficulty,
    },
    type: "default",
  }));

  const flowEdges = edges.map((edge, idx) => ({
    id: `e-${idx}-${edge.from}-${edge.to}`,
    source: edge.from,
    target: edge.to,
    markerEnd: {
      type: MarkerType.ArrowClosed,
    },
  }));

  return { positionedNodes, flowEdges };
}

export default function GraphView({ nodes, edges }) {
  const { positionedNodes, flowEdges } = useMemo(
    () => buildLayout(nodes, edges),
    [nodes, edges]
  );

  return (
    <div style={{ width: "100%", height: "600px", background: "#fff", borderRadius: "14px" }}>
      <ReactFlow nodes={positionedNodes} edges={flowEdges} fitView>
        <Background />
        <Controls />
      </ReactFlow>
    </div>
  );
}