import { BrowserRouter, Routes, Route, useNavigate, Navigate } from "react-router-dom";
import LandingPage from "./components/LandingPage";
import LoadingScreen from "./components/LoadingScreen";
import ResultsPage from "./components/ResultsPage";

export default function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/" element={<Navigate to="/home" />} />
        <Route path="/home" element={<LandingWrapper />} />
        <Route path="/loading" element={<LoadingScreen />} />
        <Route path="/analyze" element={<ResultsPage />} />
      </Routes>
    </BrowserRouter>
  );
}

function LandingWrapper() {
  const navigate = useNavigate();

  const handleAnalyze = async (file) => {
    if (!file) return alert("Upload a file");

    navigate("/loading");

    const formData = new FormData();
    formData.append("file", file);
    formData.append("language", "English");

    try {
      const response = await fetch("http://localhost:5000/analyze", {
        method: "POST",
        body: formData,
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.error || "Something went wrong");
      }

      // Map backend response to frontend format
      const mappedData = {
        risk: data.risk_label?.toLowerCase() || "moderate",
        riskScore: data.risk_score || 50,
        summary: data.summary || "",
        fullSummary: data.summary || "",
        importantPoints: data.keywords || [],
        redFlags: data.red_flags?.map(f => `${f.category}: ${f.clause}`) || [],
        flaws: data.flaws || [],
        keywords: data.keywords || [],
        governingLaw: data.governing_law || "Not specified",
        contractType: data.contract_type || "Unknown",
        translation: data.translation || {},
        // Chat session data
        sessionId: data.chat?.session_id,
        contractId: data.chat?.contract_id,
        chatEnabled: data.chat?.enabled || false,
      };

      navigate("/analyze", { state: mappedData });

    } catch (error) {
      console.error(error);
      alert("Error analyzing document: " + error.message);
      navigate("/home");
    }
  };

  return <LandingPage onAnalyze={handleAnalyze} />;
}