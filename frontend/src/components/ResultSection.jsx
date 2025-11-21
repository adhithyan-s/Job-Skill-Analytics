export default function ResultsSection({ results }) {
    if (!results || results.length === 0)
        return <p className="text-gray-500">No results yet.</p>

    return (
        <div className="p-6 border rounded-xl bg-white shadow">
            <h2 className="text-2xl font-semibold mb-4">Results</h2>

            <div className="space-y-4">
                {results.map((r, i) => (
                    <div key={i} className="p-4 border rounded-lg bg-gray-50">
                        <p className="font-medium text-gray-900">Chunk:</p>
                        <p className="mb-2">{r.chunk}</p>
                        <p className="text-sm text-gray-600">
                            Similarity: <b>{r.similarity.toFixed(2)}</b>
                            &nbsp;| Weighted: <b>{r.weighted_score.toFixed(2)}</b>
                        </p>
                    </div>
                ))}
            </div>
        </div>
    );
}