import requests
from sentence_transformers import SentenceTransformer
from flask import Flask, request, jsonify, render_template, redirect, url_for, session
import faiss
import numpy as np
from urllib3.util.retry import Retry
import os
from openai import AzureOpenAI
from requests.adapters import HTTPAdapter
from sql import sql_function
import pyodbc

app = Flask(__name__)
app.secret_key = os.getenv('FLASK_SECRET_KEY', 'change-this-secret')

# Function to read sections from file
def read_sections_from_file(file_path):
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()
    # Split content into sections
    sections = content.split("&&&&&")  # Split by delimiter

    # Remove section headers and strip extra whitespace
    sections = [section.split('\n', 1)[1].strip() for section in sections if section.strip()]

    return sections

sections = read_sections_from_file('pdf_sections.txt')

model = SentenceTransformer('all-MiniLM-L6-v2')  # You can choose other models as well

index = faiss.read_index('faiss_index.index')

def search_relevant_paragraphs(query, model, index, paragraphs, top_k=12):
    query_vector = model.encode([query])
    index = faiss.read_index('faiss_index.index')
    distances, indices = index.search(np.array(query_vector), top_k)
    relevant_paragraphs = [paragraphs[idx] for idx in indices[0]]
    return "\n\n".join(relevant_paragraphs)

def get_answer_from_openai(conversation_history):
    client = AzureOpenAI(
    api_key = os.getenv("AZURE_OPENAI_API_KEY"),  
    api_version = "2024-02-15-preview",
    azure_endpoint = os.getenv("AZURE_OPENAI_ENDPOINT"),
    azure_deployment='gpt-4o'
    )
    response = client.chat.completions.create(
    model="gpt-4o", # model = "deployment_name".
    messages=conversation_history
    )
    try:
        return response.choices[0].message.content
    except Exception as e:
        print(f"An error occurred: {e}")
        return "An error occured"
   

def answer_query(query, model, index, paragraphs, conversation_history):
    context = search_relevant_paragraphs(query, model, index, paragraphs)
    if not context:
        return "Sorry, I couldn't find any relevant information in the employee handbook."
    else:
        conversation_history.append({"role": "user", "content": query})
        conversation_history.append({"role": "system", "content": context})
        response = get_answer_from_openai(conversation_history)
        conversation_history.append({"role": "assistant", "content": response})
        return response

conversation_history=[{"role":"system","content":"You are a user-friendly chatbot for Techlogix company to give answers to prompts asked by employees of Techlogix from the given context. Techlogix is a software company and here your task is to provide answer to queries provided in the handbook. You know what is Techlogix and you should anwser all questions asked which are related to a software house or Techlogix. If the answer to any prompt in not present in the context and is not related to Techlogix reply 'This is out of my scope'. If the prompt is about company's queries but not in the given context say 'not in the handbook'. You can answer simple user prompts like greetings and wishes. Respond in proper HTML format but do not use headings unecessarily. Answer briefly."}]

# Database configuration
server = os.getenv("DB_SERVER")
database = os.getenv("DB_NAME")
db_username = os.getenv("DB_USER")
db_password = os.getenv("DB_PASSWORD")
driver = '{ODBC Driver 17 for SQL Server}'
connection_string = f'DRIVER={driver};SERVER={server};DATABASE={database};UID={db_username};PWD={db_password}'


# Connect to the database
def connect_to_database():
    return pyodbc.connect(connection_string)

# Routes
@app.route('/')
def home():
    if 'username' in session:
        return redirect(url_for('index'))
    return redirect(url_for('loginPage'))

@app.route('/login', methods=['GET', 'POST'])
def loginPage():
    if request.method == 'POST':
        data = request.json
        username = data.get('username')
        password = data.get('password')

        connection = None
        try:
            connection = connect_to_database()
            cursor = connection.cursor()
            cursor.execute("SELECT * FROM Users WHERE username = ? AND password = ?", (username, password))
            row = cursor.fetchone()

            if row:
                session['username'] = username
                session['employee_id'] = row.employee_id
                return jsonify({'message': 'Authentication successful'}), 200
            else:
                return jsonify({'message': 'Invalid username or password'}), 401
        except Exception as e:
            print('Database Error:', e)
            return jsonify({'message': 'Internal server error', 'error': str(e)}), 500
        finally:
            if connection:
                connection.close()
    return render_template('login.html')

@app.route('/chatbot')
def index():
    if 'username' in session:
        return render_template('index.html')
    return redirect(url_for('loginPage'))

@app.route('/ask', methods=['POST'])
def ask():
    data = request.json
    user_message = data['message']
    query = data.get('message')
    response = answer_query(query, model, index, sections, conversation_history)
    if 'Not in the handbook.' in response:
        response = sql_function(query, session['employee_id'])
    else:
        print(response)
    return jsonify({'response': response})

@app.route('/logout')
def logout():
    session.pop('username', None)
    return redirect(url_for('loginPage'))

if __name__ == '__main__':
    app.run(debug=True)




