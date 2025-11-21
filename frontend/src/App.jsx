import { useState } from "react";
import UploadSection from "./components/UploadSection";
import QuerySection from "./components/QuerySection";
import ResultsSection from "./components/ResultSection";

export default function App() {
  const [results, setResuts] = useState([]);

  const handleUploadComplete = (msg) => {
    console.log("PDF Uploaded:", msg);
  };

  const searchQuery = async (query) => {
    const res = await fetch("http://localhost:8000/search", {
      method: "POST",
      headers: {"Content-Type": "application/json"},
      body: JSON.stringify({ query }),
    });

    const data = await res.json();
    setResuts(data.results);
  };

  return (
  <div className="min-h-screen bg-[#B3D8FF] flex items-center justify-center p-6">
    <div className="w-full max-w-3xl bg-white shadow-xl rounded-2xl p-10">
      <h1 className="text-4xl font-bold text-center mb-10 text-gray-900">
        Job Skills Analytics
      </h1>

      <UploadSection onUploadComplete={handleUploadComplete} />
      <QuerySection onSearch={searchQuery} />
      <ResultsSection results={results} />
    </div>
  </div>
);

}