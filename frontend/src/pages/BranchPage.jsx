import { useNavigate } from "react-router-dom";
import { useState } from "react";
import { selectBranch } from "../api/stateApi";
import BranchSelector from "../components/BranchSelector";

export default function BranchPage() {
  const navigate = useNavigate();
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

    const handleSelect = async (branch) => {
  try {
    setLoading(true);
    setError("");
    await selectBranch(branch);
    navigate(branch === "generated" ? "/course/generated" : "/course/youtube");
  } catch (err) {
    setError(err?.response?.data?.detail || err.message || "Failed to select branch");
  } finally {
    setLoading(false);
  }
};

  return (
    <div className="page">
      <h1>Select Learning Branch</h1>
      <p className="subtitle">
        Choose how you want to consume the course content.
      </p>

      <BranchSelector onSelect={handleSelect} loading={loading} />
      {error && <div className="error">{error}</div>}
    </div>
  );
}