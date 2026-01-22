# Local ChatGPT Application Configuration

This project consists of three interconnected Python applications that share a common SQLite database for storing personas and conversation history. All applications work together to provide a cohesive chat experience with customizable AI personalities.

## Applications Overview

### 1. Flask Server (`server.py`)
- Provides REST APIs for chat functionality and persona management
- Handles chat requests and saves conversations to the database
- Manages persona CRUD operations
- Runs on port 8000

### 2. Langchain App (`langchain_app.py`)
- Implements advanced AI interactions using Langchain and Ollama
- Uses the shared database for persona management
- Provides personalized responses based on selected persona
- Runs as a Chainlit application

### 3. Chainlit App (`app.py`)
- Simple chat interface using Ollama
- Stores conversations in the shared database
- Provides basic chat functionality
- Runs as a Chainlit application

### 4. Next.js Frontend
- Modern web interface for chat and persona management
- Connects to the shared SQLite database
- Provides UI for selecting and managing personas
- Communicates with the Flask server for chat functionality

## Shared Database Schema

All applications use the same SQLite database file (`./local-chatgpt.db`) with the following tables:

### agent_personas Table
- `id`: INTEGER PRIMARY KEY AUTOINCREMENT
- `name`: TEXT NOT NULL
- `description`: TEXT
- `personality`: TEXT DEFAULT 'friendly'
- `communication_style`: TEXT DEFAULT 'balanced'
- `interests`: TEXT (stored as JSON string)
- `language_preference`: TEXT DEFAULT 'bn'
- `created_at`: DATETIME DEFAULT CURRENT_TIMESTAMP
- `updated_at`: DATETIME DEFAULT CURRENT_TIMESTAMP

### conversations Table
- `id`: INTEGER PRIMARY KEY AUTOINCREMENT
- `session_id`: TEXT NOT NULL
- `user_message`: TEXT NOT NULL
- `assistant_response`: TEXT NOT NULL
- `timestamp`: DATETIME DEFAULT CURRENT_TIMESTAMP

## Configuration Steps

1. **Install Dependencies**:
   ```bash
   pip install flask flask-cors sqlite3 chainlit ollama langchain-community langchain-core
   ```

2. **Start Ollama Service**:
   Make sure Ollama is running and the `qwen2.5-coder:1.5b` model is downloaded:
   ```bash
   ollama serve
   ollama pull qwen2.5-coder:1.5b
   ```

3. **Run Applications**:
   - **Flask Server**: `python server.py` (runs on http://localhost:8000)
   - **Langchain App**: `chainlit run langchain_app.py` (runs on http://localhost:8000)
   - **Chainlit App**: `chainlit run app.py` (runs on http://localhost:8000)
   - **Next.js Frontend**: `npm run dev` (runs on http://localhost:3000)

## How They Work Together

1. **Database Sharing**: All applications connect to the same SQLite database file (`./local-chatgpt.db`), allowing personas and conversations to be shared across applications.

2. **API Integration**: The Next.js frontend communicates with the Flask server's APIs for chat functionality and persona management.

3. **Persona Management**: Personas created in one application are available in all other applications.

4. **Conversation Storage**: All conversations are stored in the same database table, enabling cross-application conversation history.

## Running the Applications

1. Start the Flask server first to initialize the database:
   ```
   python server.py
   ```

2. Start Ollama service in another terminal:
   ```
   ollama serve
   ```

3. Run the Next.js frontend:
   ```
   npm run dev
   ```

4. Optionally, run Chainlit applications in separate terminals:
   ```
   chainlit run langchain_app.py
   ```
   or
   ```
   chainlit run app.py
   ```

## Environment Configuration

The `.env.local` file contains:
```
DATABASE_URL="sqlite://localhost"
```

This prevents Next.js from throwing errors about missing database configuration while using SQLite.

## Troubleshooting

- Ensure all applications are pointing to the same database file (`./local-chatgpt.db`)
- Make sure Ollama is running and the required model is downloaded
- Check that ports are not conflicting when running multiple applications
- Verify that the database tables are properly created by running the Flask server first