
import { useLocation, useNavigate } from "react-router-dom";
import { useState } from "react";
import "../index.css";

export default function ResultsPage() {
  const { state } = useLocation();
  const navigate = useNavigate();
  const [openChat, setOpenChat] = useState(false);
  const [chatMessages, setChatMessages] = useState([]);
  const [chatQuestion, setChatQuestion] = useState("");
  const [chatLoading, setChatLoading] = useState(false);

  if (!state) return <div><p>No Data</p><button onClick={() => navigate("/home")}>Go Back</button></div>;

  const getClass = () => {
    const risk = (state.risk || "moderate").toLowerCase();
    if (risk.includes("low")) return "green";
    if (risk.includes("high") || risk.includes("critical")) return "red";
    return "yellow";
  };

  const handleChatSend = async () => {
    if (!chatQuestion.trim() || !state.sessionId) return;

    setChatMessages([...chatMessages, { role: "user", content: chatQuestion }]);
    setChatQuestion("");
    setChatLoading(true);

    try {
      const response = await fetch("http://localhost:5000/chat", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          session_id: state.sessionId,
          contract_id: state.contractId,
          question: chatQuestion,
          top_k: 4,
        }),
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.error || "Chat failed");
      }

      setChatMessages(prev => [
        ...prev,
        { role: "assistant", content: data.answer, citations: data.citations }
      ]);

    } catch (error) {
      console.error(error);
      setChatMessages(prev => [
        ...prev,
        { role: "error", content: "Error: " + error.message }
      ]);
    } finally {
      setChatLoading(false);
    }
  };

  return (
    <div className="result-container">
      <button className="back-btn" onClick={() => navigate("/home")}>
        ← Back
      </button>

      <div className="result-header">
        <h1>Analysis Result</h1>
        <span className={`risk-badge ${getClass()}`}>
          {state.risk?.toUpperCase() || "MODERATE"} - {state.riskScore}/100
        </span>
      </div>

      {/* ✅ SUMMARY */}
      <div className="section">
        <h2>Summary</h2>
        <p>{state.summary || "No summary available"}</p>
      </div>

      {/* ✅ CONTRACT TYPE */}
      <div className="section">
        <h2>Contract Type</h2>
        <p><strong>{state.contractType}</strong></p>
        <p><strong>Governing Law:</strong> {state.governingLaw}</p>
      </div>

      {/* ✅ KEYWORDS */}
      <div className="section">
        <h2>Key Terms</h2>
        <div className="keyword-list">
          {state.keywords?.length > 0 ? (
            state.keywords.map((k, i) => (
              <span key={i} className="keyword-tag">{k}</span>
            ))
          ) : (
            <p>No keywords found</p>
          )}
        </div>
      </div>

      {/* ✅ RED FLAGS */}
      <div className="section">
        <h2>Risk Factors</h2>
        <ul>
          {state.redFlags?.length > 0 ? (
            state.redFlags.map((r, i) => (
              <li key={i}>⚠ {r}</li>
            ))
          ) : (
            <p>No major risks detected</p>
          )}
        </ul>
      </div>

      {/* ✅ FLAWS */}
      <div className="section">
        <h2>Important Considerations</h2>
        <ul>
          {state.flaws?.length > 0 ? (
            state.flaws.map((f, i) => (
              <li key={i}>
                <strong>{f.issue}:</strong> {f.recommendation}
              </li>
            ))
          ) : (
            <p>No specific flaws identified</p>
          )}
        </ul>
      </div>

      {/* 🤖 Chat Icon */}
      {state.chatEnabled && (
        <div className="chatbot-icon" onClick={() => setOpenChat(!openChat)}>
          💬
        </div>
      )}

      {/* 💬 Chat Popup */}
      {openChat && state.chatEnabled && (
        <div className="chat-popup">
          <div className="chat-header">
            <span>Ask About This Contract</span>
            <button onClick={() => setOpenChat(false)}>✖</button>
          </div>

          <div className="chat-body">
            {chatMessages.length === 0 ? (
              <>
                <p>🤖 Assistant</p>
                <p>Ask anything about this contract!</p>
              </>
            ) : (
              chatMessages.map((msg, i) => (
                <div key={i} className={`chat-message ${msg.role}`}>
                  <p>{msg.content}</p>
                  {msg.citations && (
                    <small>📍 Sources: Chunks {msg.citations.join(", ")}</small>
                  )}
                </div>
              ))
            )}
          </div>

          <div className="chat-input">
            <input
              type="text"
              placeholder="Ask about payment, risks, deadlines..."
              value={chatQuestion}
              onChange={(e) => setChatQuestion(e.target.value)}
              onKeyPress={(e) => e.key === "Enter" && handleChatSend()}
              disabled={chatLoading}
            />
            <button onClick={handleChatSend} disabled={chatLoading || !chatQuestion.trim()}>
              {chatLoading ? "..." : "Send"}
            </button>
          </div>
        </div>
      )}
    </div>
  );
}