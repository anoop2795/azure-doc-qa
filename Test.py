from upload import upload_pdf
from indexer import index_pdf
from qa import answer_question

# Test with any PDF you have on your computer
# Change this path to any PDF on your computer
pdf_path = r"C:\Users\asus\Downloads\AZ-104_Complete_Notes.pdf"

print("Step 1: Uploading PDF...")
file_name = upload_pdf(pdf_path)

print("\nStep 2: Indexing PDF...")
index_pdf(file_name)

print("\nStep 3: Asking a question...")
answer = answer_question("What is Azure Active Directory?")
print(f"\n🤖 Answer: {answer}")