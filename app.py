from flask import Flask, request, jsonify, render_template
import pdfplumber 
import requests
import os

app = Flask(__name__)


# Function to extract text from PDF
def extract_text_from_pdf(pdf_path):
    text = ""
    with pdfplumber.open(pdf_path) as pdf:
        for page in pdf.pages:
            text += page.extract_text()
    return text
# Load and extract text from your PDF document
pdf_path = 'Techlogix Employee Handbook.pdf'  # Change this to your actual file path
pdf_text = extract_text_from_pdf(pdf_path)

# Function to ask questions using OpenAI API
def ask_openai(question, context):
        # Define the API endpoint and headers as per the curl command
    api_url = f"{os.getenv('AZURE_OPENAI_ENDPOINT')}/openai/deployments/gpt-4o/chat/completions?api-version=2024-02-15-preview"
    headers = {
        'Content-Type': 'application/json',
        'api-key': os.getenv('AZURE_OPENAI_API_KEY')
    }

    # Define the prompt and the payload
    prompt = f"Question: {question}\nContext: {context}\nAnswer:"
    payload = {
    "messages": [{"role":"system","content":"You are a user-friendly chatbot to give answers to prompts from the given context as far as possible. If answer is not in context try to give a related answer from context or if not found say 'I don't know'. You can answer simple user prompts like greetings and wishes. Do not mention the handbook in your answers."},{"role":"user","content": prompt}],
    "max_tokens": 800,
    "temperature": 0.7,
    "frequency_penalty": 0,
    "presence_penalty": 0,
    "top_p": 0.95,

    }

    # Make the POST request to the Azure OpenAI endpoint
    response = requests.post(api_url, headers=headers, json=payload)


    # Check and print the response
    if response.status_code == 200:
        # print(response.json().get('choices')[0].get('message').get('content'))
        return response.json().get('choices')[0].get('message').get('content')
    else:
        print(f"An error occurred: {response.status_code} - {response.text}")
        return response.text

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/ask', methods=['POST'])
def ask():
    data = request.json
    question = data.get('question')
    answer = ask_openai(question, pdf_text)
    return jsonify({'answer': answer})

if __name__ == '__main__':
    app.run(debug=True)
