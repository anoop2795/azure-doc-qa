import os
from flask import Flask, request, jsonify, render_template_string
from upload import upload_pdf
from indexer import index_pdf
from qa import answer_question
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)

# Simple HTML page — all in one file for simplicity
HTML_PAGE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Doc Q&A — Azure AI App</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body { font-family: 'Segoe UI', sans-serif; background: #f0f4f8; min-height: 100vh; }
        .container { max-width: 800px; margin: 0 auto; padding: 40px 20px; }
        h1 { color: #0078d4; font-size: 28px; margin-bottom: 8px; }
        p.subtitle { color: #666; margin-bottom: 30px; }
        .card { background: white; border-radius: 12px; padding: 24px; margin-bottom: 20px; box-shadow: 0 2px 8px rgba(0,0,0,0.08); }
        .card h2 { font-size: 16px; color: #333; margin-bottom: 16px; }
        input[type="file"] { width: 100%; padding: 10px; border: 2px dashed #0078d4; border-radius: 8px; background: #f8f9ff; cursor: pointer; }
        input[type="text"] { width: 100%; padding: 12px; border: 1px solid #ddd; border-radius: 8px; font-size: 15px; outline: none; }
        input[type="text"]:focus { border-color: #0078d4; }
        button { background: #0078d4; color: white; border: none; padding: 12px 24px; border-radius: 8px; font-size: 15px; cursor: pointer; margin-top: 12px; width: 100%; }
        button:hover { background: #005fa3; }
        button:disabled { background: #aaa; cursor: not-allowed; }
        .status { padding: 12px; border-radius: 8px; margin-top: 12px; font-size: 14px; display: none; }
        .status.success { background: #e6f4ea; color: #2d7a3a; display: block; }
        .status.error { background: #fce8e8; color: #c62828; display: block; }
        .status.loading { background: #e8f0fe; color: #1a56db; display: block; }
        .answer-box { background: #f8f9ff; border-left: 4px solid #0078d4; padding: 16px; border-radius: 8px; margin-top: 16px; font-size: 15px; line-height: 1.6; color: #333; display: none; }
        .badge { display: inline-block; background: #e8f0fe; color: #0078d4; font-size: 11px; padding: 3px 10px; border-radius: 99px; margin-bottom: 12px; }
    </style>
</head>
<body>
    <div class="container">
        <h1>📄 Document Q&A</h1>
        <p class="subtitle">Upload a PDF and ask questions about it — powered by Azure AI + Groq</p>

        <!-- Upload Section -->
        <div class="card">
            <span class="badge">Step 1</span>
            <h2>Upload a PDF document</h2>
            <input type="file" id="pdfFile" accept=".pdf" />
            <button onclick="uploadFile()" id="uploadBtn">Upload & Index PDF</button>
            <div class="status" id="uploadStatus"></div>
        </div>

        <!-- Question Section -->
        <div class="card">
            <span class="badge">Step 2</span>
            <h2>Ask a question</h2>
            <input type="text" id="question" placeholder="e.g. What is Azure Active Directory?" />
            <button onclick="askQuestion()" id="askBtn">Get Answer</button>
            <div class="answer-box" id="answerBox"></div>
        </div>
    </div>

    <script>
        async function uploadFile() {
            const file = document.getElementById('pdfFile').files[0];
            if (!file) { alert('Please select a PDF file first!'); return; }

            const btn = document.getElementById('uploadBtn');
            const status = document.getElementById('uploadStatus');

            btn.disabled = true;
            btn.textContent = 'Uploading...';
            status.className = 'status loading';
            status.textContent = '⏳ Uploading and indexing your PDF... this may take 30 seconds';

            const formData = new FormData();
            formData.append('file', file);

            try {
                const response = await fetch('/upload', { method: 'POST', body: formData });
                const data = await response.json();

                if (data.success) {
                    status.className = 'status success';
                    status.textContent = '✅ ' + data.message;
                } else {
                    status.className = 'status error';
                    status.textContent = '❌ ' + data.error;
                }
            } catch (err) {
                status.className = 'status error';
                status.textContent = '❌ Upload failed. Please try again.';
            }

            btn.disabled = false;
            btn.textContent = 'Upload & Index PDF';
        }

        async function askQuestion() {
            const question = document.getElementById('question').value.trim();
            if (!question) { alert('Please type a question first!'); return; }

            const btn = document.getElementById('askBtn');
            const answerBox = document.getElementById('answerBox');

            btn.disabled = true;
            btn.textContent = 'Thinking...';
            answerBox.style.display = 'block';
            answerBox.textContent = '⏳ Finding answer...';

            try {
                const response = await fetch('/ask', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ question: question })
                });
                const data = await response.json();
                answerBox.textContent = data.answer || data.error;
            } catch (err) {
                answerBox.textContent = '❌ Something went wrong. Please try again.';
            }

            btn.disabled = false;
            btn.textContent = 'Get Answer';
        }
    </script>
</body>
</html>
"""

@app.route("/")
def home():
    return render_template_string(HTML_PAGE)

@app.route("/upload", methods=["POST"])
def upload():
    try:
        if "file" not in request.files:
            return jsonify({"success": False, "error": "No file provided"})

        file = request.files["file"]

        if not file.filename.endswith(".pdf"):
            return jsonify({"success": False, "error": "Only PDF files are allowed"})

        # Save temporarily
        temp_path = os.path.join("temp_uploads", file.filename)
        os.makedirs("temp_uploads", exist_ok=True)
        file.save(temp_path)

        # Upload to Azure Storage and index
        file_name = upload_pdf(temp_path)
        index_pdf(file_name)

        # Clean up temp file
        os.remove(temp_path)

        return jsonify({
            "success": True,
            "message": f"'{file.filename}' uploaded and indexed successfully!"
        })

    except Exception as e:
        return jsonify({"success": False, "error": str(e)})

@app.route("/ask", methods=["POST"])
def ask():
    try:
        data = request.get_json()
        question = data.get("question", "").strip()

        if not question:
            return jsonify({"error": "Please provide a question"})

        answer = answer_question(question)
        return jsonify({"answer": answer})

    except Exception as e:
        return jsonify({"error": str(e)})

if __name__ == "__main__":
    app.run(debug=True)