import os
from azure.storage.blob import BlobServiceClient
from dotenv import load_dotenv

# Load keys from .env file
load_dotenv()

def upload_pdf(file_path):
    """Upload a PDF file to Azure Blob Storage"""
    
    # Connect to Azure Storage using your connection string
    connection_string = os.getenv("AZURE_STORAGE_CONNECTION_STRING")
    blob_service_client = BlobServiceClient.from_connection_string(connection_string)
    
    # Get the 'documents' container
    container_client = blob_service_client.get_container_client("documents")
    
    # Get just the filename from the full path
    file_name = os.path.basename(file_path)
    
    # Upload the file
    with open(file_path, "rb") as data:
        container_client.upload_blob(name=file_name, data=data, overwrite=True)
    
    print(f"✅ Uploaded '{file_name}' to Azure Blob Storage")
    return file_name