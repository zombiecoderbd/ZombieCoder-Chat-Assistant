from flask import Flask, request, jsonify
from flask_cors import CORS
import sqlite3
import json
import time
from datetime import datetime
import subprocess
import sys

app = Flask(__name__)
CORS(app)  # Enable CORS for all routes

# Database setup
DB_PATH = "./local-chatgpt.db"

def init_db():
    """Initialize the SQLite database with tables."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # Create personas table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS agent_personas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            description TEXT,
            personality TEXT DEFAULT 'friendly',
            communication_style TEXT DEFAULT 'balanced',
            interests TEXT,
            language_preference TEXT DEFAULT 'bn',
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Create conversations table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS conversations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            session_id TEXT NOT NULL,
            user_message TEXT NOT NULL,
            assistant_response TEXT NOT NULL,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    conn.commit()
    conn.close()

def get_persona_by_id(persona_id):
    """Get persona by ID from database."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM agent_personas WHERE id = ?', (persona_id,))
    row = cursor.fetchone()
    conn.close()
    
    if row:
        col_names = [description[0] for description in cursor.description]
        return dict(zip(col_names, row))
    return None

def create_simple_response(message, history, persona=None):
    """Create a simple response based on message content and persona."""
    # Check if message contains Bengali characters
    is_bengali = any('\u0980' <= char <= '\u09FF' for char in message)
    
    # Use persona if provided
    if persona:
        name = persona.get('name', 'Assistant')
        personality = persona.get('personality', 'friendly')
        comm_style = persona.get('communication_style', 'balanced')
        
        if is_bengali:
            if personality == 'friendly':
                greeting = f"হ্যালো! আমি {name}। "
            elif personality == 'professional':
                greeting = f"নমস্কার, আমি {name}। "
            else:
                greeting = f"হাই! আমি {name}। "
                
            return f"{greeting}আপনি বলেছেন: \"{message}\"\n\nআমি বাংলা এবং ইংরেজি উভয় ভাষায় কথা বলতে পারি। আপনার প্রশ্নের উত্তর দেওয়ার জন্য আমি এখানে আছি।"
        else:
            if personality == 'friendly':
                greeting = f"Hello! I'm {name}. "
            elif personality == 'professional':
                greeting = f"Hello, I'm {name}. "
            else:
                greeting = f"Hi! I'm {name}. "
                
            return f"{greeting}You said: \"{message}\"\n\nI'm an AI assistant that can communicate in both Bengali and English. I'm here to help answer your questions."
    else:
        # Default response without persona
        if is_bengali:
            return f"আপনি বলেছেন: \"{message}\"\n\nআমি একটি AI সহায়ক। আমি বাংলা এবং ইংরেজি উভয় ভাষায় কথা বলতে পারি। আপনার প্রশ্নের উত্তর দেওয়ার জন্য আমি এখানে আছি।"
        else:
            return f"You said: \"{message}\"\n\nI'm an AI assistant that can communicate in both Bengali and English. I'm here to help answer your questions."

@app.route('/chat', methods=['POST'])
def chat():
    """Handle chat requests from the frontend."""
    try:
        data = request.get_json()
        message = data.get('message', '')
        history = data.get('history', [])
        persona_id = data.get('persona_id')  # Optional
        
        if not message:
            return jsonify({'error': 'Message is required'}), 400
            
        # Get persona if specified
        persona = None
        if persona_id:
            persona = get_persona_by_id(persona_id)
        
        # Generate response
        response = create_simple_response(message, history, persona)
        
        # Save conversation to database
        save_conversation("default_session", message, response)
        
        return jsonify({
            'response': response,
            'timestamp': datetime.now().isoformat()
        })
        
    except Exception as e:
        print(f"Error processing chat request: {e}")
        return jsonify({'error': 'Internal server error'}), 500

@app.route('/personas', methods=['GET'])
def get_personas():
    """Get all personas from database."""
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM agent_personas ORDER BY created_at DESC')
        rows = cursor.fetchall()
        conn.close()
        
        col_names = [description[0] for description in cursor.description]
        personas = [dict(zip(col_names, row)) for row in rows]
        
        return jsonify(personas)
        
    except Exception as e:
        print(f"Error fetching personas: {e}")
        return jsonify({'error': 'Failed to fetch personas'}), 500

@app.route('/personas', methods=['POST'])
def create_persona():
    """Create a new persona."""
    try:
        data = request.get_json()
        
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO agent_personas 
            (name, description, personality, communication_style, interests, language_preference)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (
            data.get('name'),
            data.get('description', ''),
            data.get('personality', 'friendly'),
            data.get('communication_style', 'balanced'),
            json.dumps(data.get('interests', [])),
            data.get('language_preference', 'bn')
        ))
        
        persona_id = cursor.lastrowid
        conn.commit()
        conn.close()
        
        return jsonify({'id': persona_id, 'message': 'Persona created successfully'})
        
    except Exception as e:
        print(f"Error creating persona: {e}")
        return jsonify({'error': 'Failed to create persona'}), 500

def save_conversation(session_id, user_message, assistant_response):
    """Save conversation to database."""
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO conversations 
            (session_id, user_message, assistant_response)
            VALUES (?, ?, ?)
        ''', (session_id, user_message, assistant_response))
        
        conn.commit()
        conn.close()
        
    except Exception as e:
        print(f"Error saving conversation: {e}")

if __name__ == '__main__':
    # Initialize database
    init_db()
    print("Starting Python chat server...")
    print("Server running on http://localhost:8000")
    app.run(host='localhost', port=8000, debug=True)