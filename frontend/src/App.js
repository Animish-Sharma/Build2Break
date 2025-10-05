import React, { useState } from "react";

export default function App() {
  const [file, setFile] = useState(null);
  const [duration, setDuration] = useState(45);
  const [uploading, setUploading] = useState(false);
  const [error, setError] = useState(null);
  const [result, setResult] = useState(null);

  const MAX_FILE_SIZE = 20 * 1024 * 1024; // 20MB

  const onFileChange = (e) => {
    setError(null);
    setResult(null);
    const selected = e.target.files[0];
    if (!selected) return;
    if (!selected.name.toLowerCase().endsWith(".pdf")) {
      setError("Only PDF files allowed.");
      return;
    }
    if (selected.size > MAX_FILE_SIZE) {
      setError("File size exceeds 20MB limit.");
      return;
    }
    setFile(selected);
  };

  const uploadFile = async () => {
    if (!file) return;
    setUploading(true);
    setError(null);
    setResult(null);
    const formData = new FormData();
    formData.append("file", file);
    try {
      const response = await fetch("http://localhost:8000/extract/", {
        method: "POST",
        body: formData,
      });
      if (!response.ok) {
        const data = await response.json();
        throw new Error(data.detail || "Upload failed");
      }
      const data = await response.json();
      setResult(data);
    } catch (err) {
      setError(err.message || "Unknown error");
    } finally {
      setUploading(false);
    }
  };

  return (
    <div className="min-h-screen bg-gradient-to-bl from-[#22202A] to-[#22151C] px-4 py-10">
      <header className="mb-8 text-center text-white">
        {/* Main App Title */}
        <h1 className="font-black text-transparent text-5xl sm:text-6xl bg-clip-text bg-gradient-to-r from-violet-400 via-fuchsia-400 to-pink-400 drop-shadow mb-2 tracking-tight select-none">
          PDF2VID
        </h1>
        {/* Subtitle */}
        <div className="text-xl sm:text-2xl font-semibold mt-1 mb-2 tracking-wide text-white">
          Transform research papers and documents into vertical, social-ready shorts.
        </div>
      </header>
      <div className="max-w-6xl mx-auto grid grid-cols-1 md:grid-cols-2 gap-6">
        {/* SOURCE & STYLE CARD */}
        <section className="rounded-2xl bg-black/80 shadow-lg p-8 flex flex-col gap-6 min-h-[500px]">
          <h2 className="text-lg font-bold mb-2 text-white">Source & Style</h2>
          {/* Upload PDF */}
          <div>
            <label className="block mb-1 font-semibold text-white">Upload PDF</label>
            <input
              type="file"
              accept=".pdf"
              onChange={onFileChange}
              disabled={uploading}
              className="block w-full text-sm text-gray-300 bg-[#181820] rounded border border-gray-600 
                file:mr-4 file:py-2 file:px-4 file:rounded-full file:border-0 file:text-sm file:font-semibold
                file:bg-violet-900 file:text-white hover:file:bg-violet-700 transition"
            />
            <p className="text-xs text-gray-500 mt-1">
              Only PDFs are supported for now.
            </p>
          </div>
          {/* Max Duration */}
          <div>
            <label className="block mb-1 font-semibold text-white">Max duration (seconds)</label>
            <input
              type="number"
              value={duration}
              min={1}
              max={60}
              onChange={e => setDuration(Math.min(60, Math.max(1, Number(e.target.value))))}
              className="text-sm p-1 rounded border border-gray-600 bg-[#181820] w-20 text-white"
              disabled={uploading}
            />
            <p className="text-xs text-gray-500">
              Shorts usually perform best under 60 seconds.
            </p>
          </div>
          {/* Generate Button */}
          <button
            onClick={uploadFile}
            disabled={!file || uploading}
            className={`w-full py-2 mt-2 rounded-lg font-semibold transition text-white text-base
              ${(!file || uploading)
                ? "bg-gray-700 cursor-not-allowed"
                : "bg-gradient-to-tr from-violet-700 to-purple-800 hover:from-violet-800 hover:to-purple-900 shadow-lg"}
              `}
          >
            {uploading ? "Uploading..." : "Generate Shorts"}
          </button>
          {error && <div className="text-red-400 text-sm">{error}</div>}
        </section>
        {/* LOADING / RESULT / READY CARD */}
        <section className="rounded-2xl bg-black/80 shadow-lg p-8 flex flex-col min-h-[500px] items-center justify-center">
          {uploading ? (
            <div className="flex flex-col items-center w-full h-full justify-center">
              <svg className="animate-spin h-14 w-14 text-violet-500 mb-6" xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24">
                <circle className="opacity-20" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" />
                <path className="opacity-70" fill="currentColor" d="M4 12a8 8 0 018-8v4a4 4 0 00-4 4H4z"/>
              </svg>
              <div className="text-lg font-semibold text-violet-200 animate-pulse">Generating your video...</div>
              <div className="text-sm text-gray-400 mt-2">This may take a moment for large or technical papers.</div>
            </div>
          ) : result ? (
            <div className="w-full space-y-3 text-left">
              <h2 className="text-2xl font-bold text-white mb-3 drop-shadow">Results</h2>
              <p><strong className="text-white">Category:</strong> <span className="text-violet-300">{result.category}</span></p>
              <p><strong className="text-white">Keywords:</strong> <span className="text-violet-300">{result.keywords.join(", ")}</span></p>
              <details className="bg-gray-900 rounded-lg p-3 border border-gray-700">
                <summary className="cursor-pointer font-semibold text-white hover:text-violet-400">Summary</summary>
                <p className="mt-2 whitespace-pre-line text-white">{result.summary}</p>
              </details>
              <div>
                <h3 className="text-xl font-semibold mb-2 text-white">Generated Video</h3>
                <video
                  controls
                  src={`http://localhost:8000/${result.video_path}`}
                  className="w-full rounded-lg border border-gray-700 shadow-md"
                />
              </div>
              <details className="bg-gray-900 rounded-lg p-3 border border-gray-700">
                <summary className="cursor-pointer font-semibold text-white hover:text-violet-400">Manim Code</summary>
                <pre className="mt-2 whitespace-pre-wrap font-mono text-sm max-h-40 overflow-auto text-white">{result.manim_code}</pre>
              </details>
            </div>
          ) : (
            <div className="flex flex-col items-center w-full h-full justify-center text-gray-400 opacity-80">
              <span className="mb-1 text-2xl">📝</span>
              Ready for generation: Add a PDF and generate to create a video short.
            </div>
          )}
        </section>
      </div>
    </div>
  );
}
