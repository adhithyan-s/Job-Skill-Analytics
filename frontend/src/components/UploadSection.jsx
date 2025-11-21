import { useState } from "react";

export default function UploadSection({ onUploadComplete }) {
    const [file, setFile] = useState(null)
    const [loading, setLoading] = useState(false)

    const handleFileChange = (e) => {
        setFile(e.target.files[0]);
    };

    const uploadPDF = async () => {
        if (!file) return alert("Please select a PDF!");
        setLoading(true);

        const formData = new FormData();
        formData.append("file", file);

        try {
            const res = await fetch("http://localhost:8000/upload-pdf", {
                method: "POST",
                body: formData
            });
            const data = await res.json()
            onUploadComplete(data)
        }
        catch (err) {
            console.error(err)
            alert("Upload failed.")
        }

        setLoading(false);
    };

    return (
        <div className="p-6 border rounded-xl bg-white shadow mb-6">
            <h2 className="text-2xl font-semibold mb-4">Upload PDF</h2>

            <input
                type="file"
                accept="application/pdf"
                onChange={handleFileChange}
                className="mb-4"
            />

            <button
                onClick={uploadPDF}
                className="px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700"
                disabled={loading}
            >
                {loading ? "Uploading..." : "Upload PDF"}
            </button>
        </div>
    );
}