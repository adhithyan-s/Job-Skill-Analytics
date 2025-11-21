import { useState } from "react";

export default function QuerySection({ onSearch }) {
    const [query, setQuery] = useState("");

    const runSearch = () => {
        if (!query.trim()) return alert("Enter a query!")
        onSearch(query)
    };

    return (
        <div className="p-6 border rounded-xl bg-white shadow mb-6">
            <h2 className="text-2xl font-semibold mb-4">Search</h2>

            <input
                type="text"
                className="w-full p-2 border rounded mb-3"
                placeholder="Type your query..."
                value={query}
                onChange={(e) => setQuery(e.target.value)}
            />

            <button 
                onClick={runSearch}
                className="px-4 py-2 bg-green-600 text-white rounded-lg hover:bg-green-700"
            >
                Search
            </button>
        </div>
    );
}
