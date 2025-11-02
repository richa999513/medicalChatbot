# === 1. Imports ===
import os
from langchain.document_loaders import PyPDFLoader, DirectoryLoader
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain.embeddings import HuggingFaceEmbeddings
# from langchain_pinecone import PineconeVectorStore
# from langchain_mistralai import ChatMistralAI
# from langchain.chains import create_retrieval_chain
# from langchain.chains.combine_documents import create_stuff_documents_chain
# from langchain_core.prompts import ChatPromptTemplate
# 
# from sentence_transformers import SentenceTransformer
# from dotenv import load_dotenv
# load_dotenv()   from pinecone import Pinecone, ServerlessSpec

# # === 2. Set API Keys ===
# PINECONE_API_KEY= os.getenv("PINECONE_API_KEY")
# MISTRAL_API_KEY= os.getenv("MISTRAL_API_KEY")

# ===  Load and Split PDFs ===
def load_pdf_file(folder_path):
    loader = DirectoryLoader(folder_path, glob="*.pdf", loader_cls=PyPDFLoader)
    return loader.load()

# === Split Data into Text Chunks ===
def text_split(documents):
    splitter = RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=20)
    return splitter.split_documents(documents)

# extracted_data = load_pdf_file(r"C:\Users\RICHA MISHRA\medicalChatbot\Data")
# text_chunks = text_split(extracted_data)
# print(f"Number of chunks: {len(text_chunks)}")

# === Load Embedding Model/download embedding from hugging face ===
def download_hugging_face_embedding():
    embedding = HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")
    return embedding

# embedding=download_hugging_face_embeddingd()
# # === 5. Initialize Pinecone ===
# pc = Pinecone(api_key=PINECONE_API_KEY)
# index_name = "medicalbot"

# if index_name not in pc.list_indexes():
#     pc.create_index(
#         name=index_name,
#         dimension=384,
#         metric="cosine",
#         spec=ServerlessSpec(cloud="aws", region="us-east-1")
#     )

# # === 6. Store Embeddings in Pinecone ===
# vectorstore = PineconeVectorStore.from_documents(
#     documents=text_chunks,
#     index_name=index_name,
#     embedding=embedding
# )

# # === 7. Create Retriever ===
# retriever = vectorstore.as_retriever(search_type="similarity", search_kwargs={"k": 3})

# # === 8. Define Prompt and Mistral LLM ===
# system_prompt = (
#     "You are an assistant for question-answering tasks. "
#     "Use the following pieces of retrieved context to answer the question. "
#     "If you don't know the answer, say you don't know. "
#     "Use three sentences maximum to keep the answer concise.\n\n{context}"
# )

# prompt = ChatPromptTemplate.from_messages([
#     ("system", system_prompt),
#     ("user", "{input}")
# ])

# llm = ChatMistralAI(
#     api_key=MISTRAL_API_KEY,
#     model="mistralai/Mistral-7B-Instruct-v0.3",  # or "mixtral-8x7b-instruct"
#     temperature=0.4,
#     max_tokens=500
# )

# # === 9. Create RAG Chain ===
# qa_chain = create_stuff_documents_chain(llm, prompt)
# rag_chain = create_retrieval_chain(retriever, qa_chain)

# # === 10. Ask a Question ===
# response = rag_chain.invoke({"input": "What is Acne?"})
# print(response["answer"])