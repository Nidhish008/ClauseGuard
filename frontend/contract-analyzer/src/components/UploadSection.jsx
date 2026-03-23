

// import { useState } from "react";
// import "../index.css";

// export default function UploadSection({ onAnalyze }) {
//   const [file, setFile] = useState(null);
//   const [drag, setDrag] = useState(false);

//   const handleDrop = (e) => {
//     e.preventDefault();
//     setDrag(false);
//     const droppedFile = e.dataTransfer.files[0];
//     if (droppedFile) setFile(droppedFile);
//   };

//   return (
//     <div className="upload-container">
//       <div
//         className={`upload-box ${drag ? "drag-active" : ""}`}
//         onDragOver={(e) => {
//           e.preventDefault();
//           setDrag(true);
//         }}
//         onDragLeave={() => setDrag(false)}
//         onDrop={handleDrop}
//       >
//         {!file ? (
//           <>
//             <p className="upload-text">Drag & drop your file</p>
//             <span className="or">or</span>

//             <input
//               type="file"
//               onChange={(e) => setFile(e.target.files[0])}
//             />
//           </>
//         ) : (
//           <div className="file-card">
//             <span className="file-icon">📄</span>
//             <div>
//               <p>{file.name}</p>
//               <small>{(file.size / 1024).toFixed(2)} KB</small>
//             </div>
//           </div>
//         )}
//       </div>

//       <button
//         className="analyze-btn"
//         onClick={() => onAnalyze(file)}
//         disabled={!file}
//       >
//         Analyze Document
//       </button>
//     </div>
//   );
// }


import { useState, useRef } from "react";
import "../index.css";

export default function UploadSection({ onAnalyze }) {
  const [file, setFile] = useState(null);
  const [drag, setDrag] = useState(false);
  const fileRef = useRef();

  const handleDrop = (e) => {
    e.preventDefault();
    setDrag(false);
    const droppedFile = e.dataTransfer.files[0];
    if (droppedFile) setFile(droppedFile);
  };

  return (
    <div className="upload-container">
      <div
        className={`upload-box ${drag ? "drag-active" : ""}`}
        onDragOver={(e) => {
          e.preventDefault();
          setDrag(true);
        }}
        onDragLeave={() => setDrag(false)}
        onDrop={handleDrop}
      >
        {!file ? (
          <>
            <p className="upload-text">Drag & drop your file</p>
            <span className="or">or</span>

            <button onClick={() => fileRef.current.click()}>
              Choose File
            </button>

            <input
              type="file"
              ref={fileRef}
              hidden
              onChange={(e) => setFile(e.target.files[0])}
            />
          </>
        ) : (
          <div className="file-card">
            <span className="file-icon">📄</span>
            <div>
              <p>{file.name}</p>
              <small>{(file.size / 1024).toFixed(2)} KB</small>
            </div>
          </div>
        )}
      </div>

      <button
        className="analyze-btn"
        onClick={() => onAnalyze(file)}
        disabled={!file}
      >
        Analyze Document
      </button>
    </div>
  );
}