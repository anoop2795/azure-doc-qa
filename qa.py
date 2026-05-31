import os
from azure.search.documents import SearchClient
from azure.core.credentials import AzureKeyCredential
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

# Azure Search
search_service = os.getenv("AZURE_SEARCH_SERVICE_NAME")
search_key = os.getenv("AZURE_SEARCH_API_KEY")
index_name = os.getenv("AZURE_SEARCH_INDEX_NAME")
endpoint = f"https://{search_service}.search.windows.net"
credential = AzureKeyCredential(search_key)

# Grok client
grok_client = OpenAI(
    api_key=os.getenv("GROQ_API_KEY"),
    base_url="https://api.groq.com/openai/v1"
)

def answer_question(question):
    """Search for relevant chunks and ask Grok to answer"""

    # Step 1 — Search Azure AI Search for relevant chunks
    search_client = SearchClient(
        endpoint=endpoint,
        index_name=index_name,
        credential=credential
    )

    results = search_client.search(search_text=question, top=3)

    # Step 2 — Combine the top 3 chunks into context
    context = ""
    chunks_found = 0
    for result in results:
        context += result["content"] + "\n\n"
        chunks_found += 1

    print(f"🔍 Found {chunks_found} relevant chunks")

    if not context:
        return "Sorry, I couldn't find relevant information in the documents."

    # Step 3 — Send question + context to Grok
    prompt = f"""You are a helpful assistant. Answer the question based ONLY on the context provided below.
If the answer is not in the context, say "I don't have that information in the document."

Context:
{context}

Question: {question}

Answer:"""

    response = grok_client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[{"role": "user", "content": prompt}],
        max_tokens=500
    )

    return response.choices[0].message.content