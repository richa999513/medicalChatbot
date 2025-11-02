from src.helper import load_pdf_file, text_split, download_hugging_face_embedding
from pinecone.grpc import PineconeGRPC as Pinecone
from langchain.text_splitter import RecursiveCharacterTextSplitter
from pinecone import Pinecone, ServerlessSpec
from langchain_pinecone import PineconeVectorStore
from dotenv import load_dotenv
import os

load_dotenv()   

PINECONE_API_KEY= os.getenv("PINECONE_API_KEY")

extracted_data = load_pdf_file(r"Data")
text_chunks = text_split(extracted_data)
embedding=download_hugging_face_embedding()

pc = Pinecone(api_key=PINECONE_API_KEY)
index_name = "medicalbot"

if index_name not in pc.list_indexes():
    pc.create_index(
        name=index_name,
        dimension=384,
        metric="cosine",
        spec=ServerlessSpec(cloud="aws", region="us-east-1")
    )

vectorstore = PineconeVectorStore.from_documents(
    documents=text_chunks,
    index_name=index_name,
    embedding=embedding
)