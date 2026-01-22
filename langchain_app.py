import chainlit as cl
from langchain_community.llms import Ollama
from langchain_core.prompts import ChatPromptTemplate
from langchain_community.chat_models import ChatOllama
from langchain_core.messages import HumanMessage, AIMessage
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
# Removed LLMChain import as we're using direct invocation
import sqlite3
import json
import time
from datetime import datetime
import os

# Database setup
DB_PATH = "./local-chatgpt.db"

def init_db():
    """Initialize the SQLite database with tables for agent personas and conversation history."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # Create agent personas table (same as Flask app)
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
    
    # Create conversations table (same as Flask app)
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

def get_user_preferences(persona_id):
    """Retrieve persona from the database using persona ID."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    cursor.execute('SELECT * FROM agent_personas WHERE id = ?', (persona_id,))
    row = cursor.fetchone()
    
    if row:
        col_names = [description[0] for description in cursor.description]
        persona_data = dict(zip(col_names, row))
        # Parse JSON fields if they exist
        if persona_data.get('interests'):
            try:
                persona_data['interests'] = json.loads(persona_data['interests'])
            except:
                persona_data['interests'] = []
        return persona_data
    
    conn.close()
    return None

def save_user_preferences(persona_id, preferences):
    """Save or update persona in the database."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # Convert interests to JSON if it's a list
    interests_json = json.dumps(preferences.get('interests', [])) if isinstance(preferences.get('interests'), list) else preferences.get('interests', '[]')
    
    try:
        cursor.execute('''
            INSERT OR REPLACE INTO agent_personas 
            (id, name, description, personality, communication_style, interests, language_preference, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            persona_id,
            preferences.get('name', ''),
            preferences.get('description', ''),
            preferences.get('personality', 'friendly'),
            preferences.get('communication_style', 'balanced'),
            interests_json,
            preferences.get('language_preference', 'bn'),
            datetime.now()
        ))
        conn.commit()
    except Exception as e:
        print(f"Error saving persona: {e}")
    finally:
        conn.close()

def save_conversation_message(user_id, session_id, role, message):
    """Save a conversation message to the database."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    try:
        # Map role to match user/assistant format
        assistant_response = message if role == 'assistant' else ''
        user_message = message if role == 'user' else ''
        
        cursor.execute('''
            INSERT INTO conversations 
            (session_id, user_message, assistant_response)
            VALUES (?, ?, ?)
        ''', (session_id, user_message, assistant_response))
        conn.commit()
    except Exception as e:
        print(f"Error saving conversation: {e}")
    finally:
        conn.close()

def get_recent_conversations(session_id, limit=10):
    """Retrieve recent conversations for a session."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT user_message, assistant_response, timestamp 
        FROM conversations 
        WHERE session_id = ? 
        ORDER BY timestamp DESC 
        LIMIT ?
    ''', (session_id, limit))
    
    rows = cursor.fetchall()
    conn.close()
    
    conversations = []
    for row in rows:
        # Add user message if it exists
        if row[0]:  # user_message
            conversations.append({
                'role': 'user',
                'message': row[0],
                'timestamp': row[2]
            })
        # Add assistant message if it exists
        if row[1]:  # assistant_response
            conversations.append({
                'role': 'assistant',
                'message': row[1],
                'timestamp': row[2]
            })
    
    return conversations[::-1]  # Reverse to show oldest first

def create_personalized_prompt(user_prefs):
    """Create a personalized prompt based on user preferences."""
    if not user_prefs:
        return """You are a helpful AI assistant. Respond in Bengali to the user's messages."""
    
    name = user_prefs.get('name', 'ব্যবহারকারী')
    personality = user_prefs.get('personality', 'friendly')
    style = user_prefs.get('communication_style', 'formal')
    interests = user_prefs.get('interests', [])
    
    # Create a personalized prompt based on user preferences
    if personality == 'friendly':
        tone = "warm and friendly"
    elif personality == 'professional':
        tone = "professional and formal"
    elif personality == 'humorous':
        tone = "light-hearted and humorous"
    else:
        tone = "helpful and informative"
    
    if style == 'formal':
        greeting = f"{name} মহোদয়, আপনাকে স্বাগতম!"
    elif style == 'casual':
        greeting = f"হ্যালো {name}! কেমন আছো?"
    else:
        greeting = f"নমস্কার {name}!"
    
    interests_str = ", ".join(interests) if interests else "কোনো নির্দিষ্ট আগ্রহ নেই"
    
    prompt = f"""You are a {tone} AI assistant designed specifically for {name}. 
    {greeting}
    
    User Information:
    - Personality preference: {personality}
    - Communication style: {style}
    - Interests: {interests_str}
    
    Always respond in Bengali (Bangla) language.
    Adjust your communication style according to the user's preferences.
    Be helpful, respectful, and engage with topics the user is interested in.
    """
    
    return prompt

# Initialize database
init_db()

@cl.on_chat_start
async def start_chat():
    # Get persona ID (using a default for now, in a real app this would come from user selection)
    persona_id = cl.user_session.get("persona_id", 1)  # Default to first persona
    
    # Load persona
    persona = get_user_preferences(persona_id)
    
    # If no persona exists, create a default one
    if not persona:
        default_prefs = {
            "name": "Default Assistant",
            "personality": "friendly",
            "communication_style": "balanced",
            "interests": [],
            "language_preference": "bn"
        }
        save_user_preferences(persona_id, default_prefs)
        persona = get_user_preferences(persona_id)
    
    # Create personalized prompt
    system_prompt = create_personalized_prompt(persona)
    
    # Initialize the LLM
    llm = Ollama(model="qwen2.5-coder:1.5b")
    
    # Create prompt template with message history
    prompt_template = ChatPromptTemplate.from_messages([
        ("system", system_prompt),
        MessagesPlaceholder(variable_name="chat_history"),
        ("human", "{input}")
    ])
    
    # Create the chain
    conversation_chain = prompt_template | llm
    
    # Store the chain in the session
    cl.user_session.set("conversation_chain", conversation_chain)
    cl.user_session.set("persona_id", persona_id)
    
    # Send welcome message
    welcome_msg = f"হ্যালো {persona.get('name', 'বন্ধু')}! আপনার ব্যক্তিগত এআই সহকারীতে স্বাগতম। আপনি কেমন আছেন? আপনার স্বার্থ বা পছন্দগুলি আমি জানতে চাই।"
    await cl.Message(content=welcome_msg).send()

async def collect_user_preferences(user_id):
    """Collect user preferences through a series of questions."""
    # Ask for user name
    name_msg = cl.Message(content="আপনার নাম কী? (আপনার নাম লিখুন)")
    await name_msg.send()
    
    name_response = await cl.AskUserMessage(content="আপনার নাম লিখুন:", timeout=30).send()
    if not name_response:
        name = "ব্যবহারকারী"
    else:
        name = name_response["output"]
    
    # Ask for personality preference
    personality_msg = cl.Message(content="আপনি কেমন এআই সহকারী চান? নিচের কোন ধরনের সহকারী পছন্দ করবেন?")
    await personality_msg.send()
    
    personality_options = [
        {"id": "friendly", "label": "বন্ধুতোপাদ ও সহজাত"},
        {"id": "professional", "label": "পেশাদার ও ঔপচারিক"},
        {"id": "humorous", "label": "হাস্যরসপূর্ণ ও হালকা"}
    ]
    
    # Simple text-based selection for personality
    personality_text = "আপনার পছন্দের সহকারীর ধরন নির্বাচন করুন:\n"
    for i, opt in enumerate(personality_options, 1):
        personality_text += f"{i}. {opt['label']} ({opt['id']})\n"
    personality_text += "\nঅনুগ্রহ করে নম্বর বা নাম লিখুন (উদাহরণ: 1 বা friendly):"
    
    personality_msg = cl.Message(content=personality_text)
    await personality_msg.send()
    
    personality_response = await cl.AskUserMessage(content="পছন্দের ধরন নির্বাচন করুন (সংখ্যা বা নাম):", timeout=60).send()
    if not personality_response:
        personality = "friendly"
    else:
        response_text = personality_response["output"].strip().lower()
        # Match by number or text
        if response_text.isdigit():
            idx = int(response_text) - 1
            if 0 <= idx < len(personality_options):
                personality = personality_options[idx]["id"]
            else:
                personality = "friendly"  # default
        else:
            # Try to match by text
            matched = False
            for opt in personality_options:
                if response_text in [opt["id"], opt["label"].lower()]:
                    personality = opt["id"]
                    matched = True
                    break
            if not matched:
                personality = "friendly"  # default
    
    if not personality_response or not personality_response.get("personality"):
        personality = "friendly"
    else:
        personality = personality_response["personality"]
    
    # Ask for communication style
    style_msg = cl.Message(content="আপনি কেমন ভাবে কথা বলতে পছন্দ করবেন?")
    await style_msg.send()
    
    style_options = [
        {"id": "formal", "label": "ঔপচারিক (আপনি হিসেবে)"},
        {"id": "casual", "label": "অনৌপচারিক (তুমি হিসেবে)"},
        {"id": "balanced", "label": "ভারসাম্যপূর্ণ"}
    ]
    
    # Simple text-based selection for communication style
    style_text = "আপনার পছন্দের কথোপকথনের ধরন নির্বাচন করুন:\n"
    for i, opt in enumerate(style_options, 1):
        style_text += f"{i}. {opt['label']} ({opt['id']})\n"
    style_text += "\nঅনুগ্রহ করে নম্বর বা নাম লিখুন (উদাহরণ: 1 বা formal):"
    
    style_msg = cl.Message(content=style_text)
    await style_msg.send()
    
    style_response = await cl.AskUserMessage(content="পছন্দের ধরন নির্বাচন করুন (সংখ্যা বা নাম):", timeout=60).send()
    if not style_response:
        communication_style = "balanced"
    else:
        response_text = style_response["output"].strip().lower()
        # Match by number or text
        if response_text.isdigit():
            idx = int(response_text) - 1
            if 0 <= idx < len(style_options):
                communication_style = style_options[idx]["id"]
            else:
                communication_style = "balanced"  # default
        else:
            # Try to match by text
            matched = False
            for opt in style_options:
                if response_text in [opt["id"], opt["label"].lower()]:
                    communication_style = opt["id"]
                    matched = True
                    break
            if not matched:
                communication_style = "balanced"  # default
    
    if not style_response or not style_response.get("style"):
        communication_style = "balanced"
    else:
        communication_style = style_response["style"]
    
    # Ask for interests
    interests_msg = cl.Message(content="আপনার কী কী আগ্রহের বিষয় আছে? কমা দিয়ে আলাদা করে লিখুন (যেমন: প্রোগ্রামিং, সঙ্গীত, খেলাধুলা)")
    await interests_msg.send()
    
    interests_response = await cl.AskUserMessage(content="আপনার আগ্রহের বিষয়গুলি লিখুন:", timeout=30).send()
    if not interests_response:
        interests = []
    else:
        interests_input = interests_response["output"]
        interests = [interest.strip() for interest in interests_input.split(",") if interest.strip()]
    
    # Save preferences
    preferences = {
        "name": name,
        "personality": personality,
        "communication_style": communication_style,
        "interests": interests,
        "language_preference": "bn"
    }
    
    save_user_preferences(user_id, preferences)

@cl.on_message
async def main(message: cl.Message):
    # Get the conversation chain from session
    conversation_chain = cl.user_session.get("conversation_chain")
    persona_id = cl.user_session.get("persona_id")
    
    if not conversation_chain:
        await cl.Message(content="দুঃখিত, আমি এখনও সেট আপ করছি। অনুগ্রহ করে কিছুক্ষণ অপেক্ষা করুন।").send()
        return
    
    # Get persona to customize response
    persona = get_user_preferences(persona_id)
    
    # Get chat history
    chat_history = cl.user_session.get("chat_history", [])
    
    # Process the message through the conversation chain
    response = await conversation_chain.ainvoke({
        "input": message.content,
        "chat_history": chat_history
    })
    
    # Extract the response text
    if hasattr(response, 'content'):
        response_text = response.content
    else:
        response_text = str(response)
    
    # Update chat history
    chat_history.extend([
        HumanMessage(content=message.content),
        AIMessage(content=response_text)
    ])
    cl.user_session.set("chat_history", chat_history)
    
    # Save the conversation to the database
    save_conversation_message(persona_id, "current_session", "user", message.content)
    save_conversation_message(persona_id, "current_session", "assistant", response_text)
    
    # Send the response back to the user
    await cl.Message(content=response_text).send()