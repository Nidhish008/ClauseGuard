import "../index.css";

export default function LoadingScreen() {
  return (
    <div className="loading-container">
      <div className="spinner"></div>
      <h2>Analyzing...</h2>
      <p>Extracting insights & detecting risks</p>
    </div>
  );
}