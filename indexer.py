import os
from azure.storage.blob import BlobServiceClient
from azure.search.documents import SearchClient
from azure.search.documents.indexes import SearchIndexClient
from azure.search.documents.indexes.models import (
    SearchIndex, SimpleField, SearchableField, SearchFieldDataType
)
from azure.core.credentials import AzureKeyCredential
from dotenv import load_dotenv
import PyPDF2
import io

load_dotenv()

# Azure Search settings
search_service = os.getenv("AZURE_SEARCH_SERVICE_NAME")
search_key = os.getenv("AZURE_SEARCH_API_KEY")
index_name = os.getenv("AZURE_SEARCH_INDEX_NAME")
endpoint = f"https://{search_service}.search.windows.net"
credential = AzureKeyCredential(search_key)

def create_index_if_not_exists():
    """Create the search index if it doesn't already exist"""
    
    index_client = SearchIndexClient(endpoint=endpoint, credential=credential)
    
    # Define what fields each document chunk will have
    fields = [
        SimpleField(name="id", type=SearchFieldDataType.String, key=True),
        SearchableField(name="content", type=SearchFieldDataType.String),
        SimpleField(name="source", type=SearchFieldDataType.String, filterable=True),
        SimpleField(name="chunk_number", type=SearchFieldDataType.Int32)
    ]
    
    index = SearchIndex(name=index_name, fields=fields)
    index_client.create_or_update_index(index)
    print(f"✅ Search index '{index_name}' is ready")

def split_text_into_chunks(text, chunk_size=500):
    """Split large text into smaller chunks of ~500 words"""
    
    words = text.split()
    chunks = []
    
    for i in range(0, len(words), chunk_size):
        chunk = " ".join(words[i:i + chunk_size])
        chunks.append(chunk)
    
    return chunks

def index_pdf(file_name):
    """Download PDF from storage and index its contents"""
    
    # Step 1 — Download PDF from Blob Storage
    connection_string = os.getenv("AZURE_STORAGE_CONNECTION_STRING")
    blob_service_client = BlobServiceClient.from_connection_string(connection_string)
    blob_client = blob_service_client.get_blob_client(container="documents", blob=file_name)
    
    pdf_data = blob_client.download_blob().readall()
    print(f"📥 Downloaded '{file_name}' from storage")
    
    # Step 2 — Extract text from PDF
    pdf_reader = PyPDF2.PdfReader(io.BytesIO(pdf_data))
    full_text = ""
    for page in pdf_reader.pages:
        full_text += page.extract_text() + " "
    
    print(f"📄 Extracted text from {len(pdf_reader.pages)} pages")
    
    # Step 3 — Split into chunks
    chunks = split_text_into_chunks(full_text)
    print(f"✂️  Split into {len(chunks)} chunks")
    
    # Step 4 — Send chunks to Azure AI Search
    create_index_if_not_exists()
    search_client = SearchClient(endpoint=endpoint, index_name=index_name, credential=credential)
    
    documents = []
    for i, chunk in enumerate(chunks):
        documents.append({
            "id": f"{file_name.replace('.', '_').replace(' ', '_')}-chunk-{i}",
            "content": chunk,
            "source": file_name,
            "chunk_number": i
        })
    
    search_client.upload_documents(documents=documents)
    print(f"✅ Indexed {len(chunks)} chunks into Azure AI Search")