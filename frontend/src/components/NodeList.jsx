export default function NodeList({ nodes, edges, suggestedOrder }) {
  return (
    <div className="card">
      <h2>Learning Path</h2>

      <h3>Suggested Order</h3>
      <ol>
        {suggestedOrder.map((id) => (
          <li key={id}>{id}</li>
        ))}
      </ol>

      <h3>Nodes</h3>
      <div className="node-list">
        {nodes.map((node) => (
          <div className="node-item" key={node.id}>
            <strong>{node.id}</strong> — {node.title}
            <div className="muted">{node.one_line_goal}</div>
            {/* <div className="muted">Difficulty: {node.difficulty}</div> */}
          </div>
        ))}
      </div>

      <h3>Edges</h3>
      <ul>
        {edges.map((edge, index) => (
          <li key={index}>
            {edge.from} → {edge.to}
          </li>
        ))}
      </ul>
    </div>
  );
}