#!/usr/bin/env python3
"""
Script to initialize the database with sample personas
that can be used by all applications (Next.js, Flask, Langchain)
"""

import sqlite3
import json

def init_sample_personas():
    """Initialize the database with sample personas."""
    conn = sqlite3.connect('./local-chatgpt.db')
    cursor = conn.cursor()
    
    # Sample personas
    sample_personas = [
        {
            'name': 'Friendly Assistant',
            'description': 'A helpful and friendly AI assistant',
            'personality': 'friendly',
            'communication_style': 'balanced',
            'interests': json.dumps(['technology', 'science', 'education']),
            'language_preference': 'bn'
        },
        {
            'name': 'Professional Advisor',
            'description': 'A professional and formal AI advisor',
            'personality': 'professional',
            'communication_style': 'formal',
            'interests': json.dumps(['business', 'finance', 'strategy']),
            'language_preference': 'en'
        },
        {
            'name': 'Creative Companion',
            'description': 'A creative and humorous AI companion',
            'personality': 'humorous',
            'communication_style': 'casual',
            'interests': json.dumps(['art', 'music', 'literature', 'entertainment']),
            'language_preference': 'bn'
        }
    ]
    
    # Insert sample personas if they don't exist
    for persona in sample_personas:
        cursor.execute('''
            INSERT OR IGNORE INTO agent_personas 
            (name, description, personality, communication_style, interests, language_preference)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (
            persona['name'],
            persona['description'],
            persona['personality'],
            persona['communication_style'],
            persona['interests'],
            persona['language_preference']
        ))
    
    conn.commit()
    conn.close()
    print("Sample personas initialized successfully!")

if __name__ == "__main__":
    init_sample_personas()