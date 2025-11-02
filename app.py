# app.py - Main Flask Application

from flask import Flask, render_template, request, jsonify
from src.helper import download_hugging_face_embedding
from langchain_pinecone import PineconeVectorStore
from langchain_mistralai import ChatMistralAI
from langchain.chains.retrieval import create_retrieval_chain
from langchain.chains.combine_documents import create_stuff_documents_chain
from langchain_core.prompts import ChatPromptTemplate
from dotenv import load_dotenv
from src.prompt import system_prompt
from pinecone import Pinecone
import os

# === Load environment variables ===
load_dotenv()

# === Initialize Flask app ===
app = Flask(__name__)

# === API Keys ===
PINECONE_API_KEY = os.getenv("PINECONE_API_KEY")
MISTRAL_API_KEY = os.getenv("MISTRAL_API_KEY")

# === Initialize embedding model ===
embedding = download_hugging_face_embedding()

# === Initialize Pinecone ===
pc = Pinecone(api_key=PINECONE_API_KEY)
index_name = "medicalbot"

# Connect to existing index (already created in store_index.py)
index_list = [idx["name"] for idx in pc.list_indexes()]
if index_name not in index_list:
    raise ValueError(f"Pinecone index '{index_name}' not found. Run store_index.py first.")

vectorstore = PineconeVectorStore.from_existing_index(index_name=index_name, embedding=embedding)

# === Create Retriever, Prompt, and LLM once ===
retriever = vectorstore.as_retriever(search_type="similarity", search_kwargs={"k": 3})

prompt = ChatPromptTemplate.from_messages([
    ("system", system_prompt),
    ("user", "{input}")
])

llm = ChatMistralAI(
    api_key=MISTRAL_API_KEY,
    model="open-mistral-7b",
    temperature=0.4,
    max_tokens=500
)

qa_chain = create_stuff_documents_chain(llm, prompt)
rag_chain = create_retrieval_chain(retriever, qa_chain)

# === Routes ===

@app.route('/')
def index():
    """Render the main chat interface"""
    return render_template('index.html')


@app.route('/api/chat', methods=['GET', 'POST'])
def chat():
    """Handle chat messages and return LLM responses"""
    message = None

    # Handle both GET and POST
    if request.method == 'POST':
        # Try JSON first, then form data
        data = request.get_json(silent=True)
        if data and 'message' in data:
            message = data['message']
        else:
            message = request.form.get('message')
    else:
        # For GET requests like /api/chat?message=Hello
        message = request.args.get('message')

    if not message:
        return jsonify({"error": "No message provided"}), 400

    print(f"User Input: {message}")

    try:
        response = rag_chain.invoke({"input": message})
        answer = response.get("answer", "Sorry, I couldn’t generate a response.")
        print("Response:", answer)
        return jsonify({"answer": answer})
    except Exception as e:
        print("Error during LLM invocation:", e)
        return jsonify({"error": str(e)}), 500


if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
