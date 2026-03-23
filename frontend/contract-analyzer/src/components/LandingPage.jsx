import UploadSection from "./UploadSection";
import "../index.css";

export default function LandingPage({ onAnalyze }) {
  return (
    <div className="container">
      <h1 className="title">Understand Before You Agree</h1>
      <p className="subtitle">
        Instantly analyze contracts and uncover hidden risks in plain English.
      </p>

      <div className="upload-card">
        <UploadSection onAnalyze={onAnalyze} />
      </div>

      <div className="features">
        <div className="card">
          <h3>Smart Summary</h3>
          <p>Convert complex legal language into clear explanations.</p>
        </div>

        <div className="card">
          <h3>Risk Detection</h3>
          <p>Identify hidden clauses, obligations, and risks.</p>
        </div>

        <div className="card">
          <h3>User Friendly</h3>
          <p>Simple interface designed for non-legal users.</p>
        </div>
      </div>
    </div>
  );
}