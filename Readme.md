# 📄 Azure Document Q&A

An AI-powered document Q&A app built with Azure cloud services and Groq LLM.

## 🚀 Live Demo
[https://azure-doc-qa.onrender.com](https://azure-doc-qa.onrender.com)

## 💡 What it does
Upload any PDF document and ask questions about it in plain English. 
The app finds the most relevant sections and generates accurate answers.

## 🏗️ Architecture
- **Azure Blob Storage** — stores uploaded PDF files
- **Azure AI Search** — indexes and searches document chunks
- **Groq (Llama 3)** — generates answers from relevant chunks
- **Flask** — Python web framework
- **Render** — free cloud hosting

## 🧠 How it works (RAG)
1. PDF is uploaded to Azure Blob Storage
2. Text is extracted and split into chunks
3. Chunks are indexed in Azure AI Search
4. User asks a question
5. Top 3 relevant chunks are retrieved
6. Groq AI generates an answer from those chunks

## 🛠️ Tech Stack
Python, Flask, Azure SDK, Groq API, Gunicorn

## ⚙️ Setup
1. Clone the repo
2. Create `.env` with your API keys
3. Run `pip install -r requirements.txt`
4. Run `python app.py`