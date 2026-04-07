# IntelliQuery - AI-Powered Enterprise Chatbot

An intelligent chatbot that combines **Retrieval-Augmented Generation (RAG)** with **Natural Language to SQL** to answer employee queries from both document knowledge bases and live databases.

Built during the **Techlogix AI Hackathon 2024**.

## Architecture

```
User Query
    |
    v
Semantic Search (FAISS + Sentence Transformers)
    |
    +--> Found in documents? --> GPT-4o generates answer from context (RAG)
    |
    +--> Not in documents? --> GPT-4o generates SQL --> Executes on MSSQL --> Returns results
```

## Features

- **RAG Pipeline**: Extracts text from PDF documents, creates vector embeddings using Sentence Transformers (`all-MiniLM-L6-v2`), and indexes them with FAISS for semantic search
- **Natural Language to SQL**: Converts employee questions into SQL queries against an HR database (attendance, leaves, timesheets, projects, reimbursements)
- **Multi-turn Conversations**: Maintains conversation history for context-aware responses
- **User Authentication**: Login system with session management
- **Azure OpenAI Integration**: Uses GPT-4o deployed on Azure for response generation

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Backend | Python, Flask |
| LLM | Azure OpenAI (GPT-4o) |
| Vector Search | FAISS, Sentence Transformers |
| Database | Microsoft SQL Server |
| Frontend | HTML, CSS, JavaScript |

## Setup

1. **Clone the repository**
   ```bash
   git clone https://github.com/YOUR_USERNAME/IntelliQuery.git
   cd IntelliQuery
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure environment variables**
   ```bash
   cp .env.example .env
   # Edit .env with your actual credentials
   ```

4. **Prepare the vector index** (requires your PDF document)
   ```bash
   python store_data.py
   ```

5. **Run the application**
   ```bash
   python main.py
   ```

## Project Structure

```
.
├── main.py            # Flask app with RAG pipeline and routes
├── app.py             # Simplified version (PDF context only)
├── sql.py             # Natural language to SQL module
├── store_data.py      # PDF processing and FAISS index creation
├── templates/
│   ├── index.html     # Chat interface
│   └── login.html     # Login page
├── static/            # CSS, JS, and assets
├── requirements.txt
└── .env.example
```

## How It Works

1. **Document Ingestion**: `store_data.py` extracts text from PDF, splits it into ~100-word sections, encodes them using Sentence Transformers, and stores vectors in a FAISS index.

2. **Query Processing**: When a user asks a question, the system encodes the query and searches FAISS for the top-12 most relevant document sections.

3. **Response Generation**: The retrieved context is sent to GPT-4o along with conversation history to generate a grounded response.

4. **SQL Fallback**: If the answer is not found in documents, the query is routed to the SQL module where GPT-4o generates a SQL query against the HR database schema, executes it, and returns formatted results.
