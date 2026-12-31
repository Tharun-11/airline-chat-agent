# Airline Chat Agent

An airline FAQ chat application that combines semantic retrieval with generative AI. A React chat interface sends questions to a FastAPI backend, which retrieves relevant FAQs from a persistent ChromaDB collection and can use Groq to compose a response.

## Tech stack and tools

- **Frontend:** React 19, TypeScript, Vite, Redux Toolkit, React Redux
- **Backend:** Python, FastAPI, Uvicorn, Pydantic
- **AI and retrieval:** Groq API, Sentence Transformers (`all-MiniLM-L6-v2`), ChromaDB
- **Data and configuration:** Pandas, python-dotenv
- **Testing/data utilities:** Python test scripts and CSV FAQ datasets

## Prerequisites

- Python 3.10 or later
- Node.js 18 or later and npm
- A Groq API key

## Initialize the repository

From the repository root:

1. Create and activate a Python virtual environment:

   ```powershell
   py -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```

   On macOS/Linux:

   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   ```

2. Install backend dependencies:

   ```powershell
   python -m pip install --upgrade pip
   python -m pip install -r backend/requirements.txt
   ```

3. Configure the backend. Create `backend/.env` with:

   ```dotenv
   GROQ_API_KEY=your_groq_api_key
   GROQ_MODEL=your_groq_model
   ```

4. Build or refresh the persistent FAQ collection:

   ```powershell
   python backend/src/ingest_data.py
   ```

   The included `backend/chroma_storage` directory already contains persisted data. Re-run ingestion after changing the FAQ CSV or to recreate the collection.

5. Install frontend dependencies:

   ```powershell
   cd frontend
   npm install
   ```

## Run the application

Start the backend from the repository root:

```powershell
uvicorn backend.src.api:app --reload
```

The API is available at `http://127.0.0.1:8000`. Open `http://127.0.0.1:8000/docs` for the interactive Swagger API documentation.

In another terminal, start the frontend:

```powershell
cd frontend
npm run dev
```

Open `http://localhost:5173` in a browser.

The frontend uses `http://127.0.0.1:8000` by default. To use another backend URL, create `frontend/.env.local`:

```dotenv
VITE_API_URL=http://127.0.0.1:8000
```

## Verify and test

Check backend health:

```powershell
Invoke-RestMethod http://127.0.0.1:8000/health
```

Run the backend test scripts from `backend/test` with the virtual environment active:

```powershell
cd backend/test
python test_functional.py
python test_adversarial.py
```

These tests generate answers and compare them using Groq, so they require `GROQ_API_KEY`.

Build the frontend for production:

```powershell
cd frontend
npm run build
```

## Project structure

```text
backend/
  resources/       FAQ source and test CSV files
  src/             FastAPI application, RAG chatbot, and ingestion script
  chroma_storage/  Persistent ChromaDB collection
  test/            Functional, adversarial, and similarity test utilities
frontend/
  src/             React UI, Redux store, and API client
```
