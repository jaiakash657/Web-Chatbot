import React, { useState } from "react";

const SummaryPanel = () => {
  const [summary, setSummary] = useState("");

  const getSummary = async () => {
    const call_id = "call_" + Date.now(); // Replace with your actual call_id
    const res = await fetch("http://127.0.0.1:8000/summary", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ call_id }),
    });
    const data = await res.json();
    setSummary(data?.summary?.summary_text || "No summary available");
  };

  return (
    <div className="w-full max-w-xl bg-gray-50 border rounded-xl p-4 shadow-md">
      <div className="flex justify-between items-center mb-3">
        <h2 className="font-semibold text-gray-700">Call Summary</h2>
        <button
          onClick={getSummary}
          className="bg-blue-600 text-white px-4 py-1.5 rounded-lg hover:bg-blue-700"
        >
          Fetch Summary
        </button>
      </div>
      <p className="text-gray-700">{summary}</p>
    </div>
  );
};

export default SummaryPanel;
