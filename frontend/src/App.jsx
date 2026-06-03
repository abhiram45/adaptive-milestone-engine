import { Routes, Route, Navigate } from "react-router-dom";
import HomePage from "./pages/HomePage";
import InitialQuizPage from "./pages/InitialQuizPage";
import MilestoneSelectionPage from "./pages/MilestoneSelectionPage";
import LearningPathPage from "./pages/LearningPathPage";
import BranchPage from "./pages/BranchPage";
import GeneratedCoursePage from "./pages/GeneratedCoursePage";
import YouTubeCoursePage from "./pages/YouTubeCoursePage";
import PostQuizPage from "./pages/PostQuizPage";
import SummaryPage from "./pages/SummaryPage";

export default function App() {
  return (
    <div className="app-shell">
      <Routes>
        <Route path="/" element={<HomePage />} />
        <Route path="/quiz/initial" element={<InitialQuizPage />} />
        <Route path="/milestone" element={<MilestoneSelectionPage />} />
        <Route path="/learning-path" element={<LearningPathPage />} />
        <Route path="/branch" element={<BranchPage />} />
        <Route path="/course/generated" element={<GeneratedCoursePage />} />
        <Route path="/course/youtube" element={<YouTubeCoursePage />} />
        <Route path="/quiz/post" element={<PostQuizPage />} />
        <Route path="/summary" element={<SummaryPage />} />
        <Route path="*" element={<Navigate to="/" replace />} />
      </Routes>
    </div>
  );
}