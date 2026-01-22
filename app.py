import chainlit as cl
import ollama
from typing import List, Dict, Any
import json
import time
import sqlite3

@cl.on_chat_start
async def start_chat():
    # Initialize conversation history
    cl.user_session.set(
        "interaction",
        [
            {
                "role": "system",
                "content": "You are Qwen, a helpful AI assistant created by Alibaba Cloud. Provide clear, accurate, and helpful responses.",
            }
        ],
    )
    
    # Load conversation history from local storage
    conversation_history = await load_conversation_history()
    cl.user_session.set("conversation_history", conversation_history)
    
    # Update sidebar with conversation history
    await update_sidebar(conversation_history)
    
    # Send welcome message
    await cl.Message(
        content="Hello! I'm your local Qwen assistant. How can I help you today?",
        author="Qwen Assistant"
    ).send()

async def load_conversation_history():
    """Load conversation history from browser local storage"""
    try:
        # Note: Chainlit doesn't support local storage yet, using session storage
        history = cl.user_session.get("conversation_history", [])
        return history
    except Exception as e:
        print(f"Error loading conversation history: {e}")
        return []

async def save_conversation_history(history):
    """Save conversation history to session storage"""
    try:
        # Save conversation history to session (Chainlit doesn't support browser local storage yet)
        cl.user_session.set("conversation_history", history)
    except Exception as e:
        print(f"Error saving conversation history: {e}")

async def update_sidebar(conversation_history):
    """Update the sidebar with conversation history"""
    # Prepare conversation list for sidebar
    conversation_list = []
    for i, conv in enumerate(conversation_history[-10:]):  # Show last 10 conversations
        timestamp = time.strftime('%H:%M %d/%m', time.localtime(conv.get('timestamp', 0)))
        conversation_list.append(
            f"- [{timestamp}] {conv['title'][:50]}..." if len(conv['title']) > 50 else f"- [{timestamp}] {conv['title']}"
        )
    
    # Join conversations or show default message
    conversations_str = "\n".join(conversation_list) if conversation_list else "No conversations yet"
    
    # Create sidebar content
    sidebar_content = f"""# Conversation History

{conversations_str}"""
    
    # Send as a system message for now (Chainlit sidebar implementation differs)
    # In a real implementation, we would use Chainlit's sidebar feature
    pass  # Sidebar functionality is limited in this version

@cl.step(type="tool")
async def tool(input_message: str, image=None):
    """Process user message and get response from Qwen model"""
    interaction = cl.user_session.get("interaction")
    
    # Add user message to interaction history
    if image:
        interaction.append({
            "role": "user",
            "content": input_message,
            "images": image
        })
    else:
        interaction.append({
            "role": "user",
            "content": input_message
        })
    
    try:
        # Get response from qwen2.5-coder model
        response = ollama.chat(
            model="qwen2.5-coder:1.5b",
            messages=interaction,
            stream=False
        )
        
        # Add assistant response to interaction history
        interaction.append({
            "role": "assistant",
            "content": response['message']['content']
        })
        
        return response
    except Exception as e:
        # Handle Ollama connection errors
        error_msg = f"❌ Error connecting to Ollama: {str(e)}\n\nPlease make sure:\n1. Ollama is running (`ollama serve`)\n2. The qwen2.5-coder:1.5b model is downloaded\n3. Try refreshing the page"
        return {'message': {'content': error_msg}}

@cl.on_message 
async def main(message: cl.Message):
    """Handle incoming user messages"""
    # Check for images in the message
    images = [file for file in message.elements if "image" in file.mime]
    
    # Process the message
    if images:
        tool_res = await tool(message.content, [i.path for i in images])
    else:
        tool_res = await tool(message.content)
    
    # Send response
    response_content = tool_res['message']['content']
    await cl.Message(content=response_content).send()
    
    # Save conversation to history
    await save_conversation(message.content, response_content)

# Database setup
DB_PATH = "./local-chatgpt.db"

def init_db():
    """Initialize the SQLite database with required tables."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # Create agent personas table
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

# Initialize database on startup
init_db()

async def save_conversation(user_message: str, ai_response: str):
    """Save the current conversation to database"""
    try:
        # Save to database
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO conversations (session_id, user_message, assistant_response)
            VALUES (?, ?, ?)
        ''', ('default_session', user_message, ai_response))
        
        conn.commit()
        conn.close()
        
        # Also keep the in-session history for sidebar
        conversation_history = cl.user_session.get("conversation_history", [])
        
        # Create conversation entry
        conversation_entry = {
            "title": user_message[:100],  # First 100 characters as title
            "timestamp": time.time(),
            "messages": [
                {"role": "user", "content": user_message},
                {"role": "assistant", "content": ai_response}
            ]
        }
        
        # Add to history
        conversation_history.append(conversation_entry)
        
        # Keep only last 50 conversations
        if len(conversation_history) > 50:
            conversation_history = conversation_history[-50:]
        
        # Save to session and local storage
        cl.user_session.set("conversation_history", conversation_history)
        await save_conversation_history(conversation_history)
        
        # Update sidebar
        await update_sidebar(conversation_history)
        
    except Exception as e:
        print(f"Error saving conversation: {e}")
