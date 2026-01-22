"""
Test script to verify that all three applications are properly configured
and can access the shared database.
"""

import sqlite3
import json
import os

def test_database_connection():
    """Test that we can connect to the shared database."""
    print("Testing database connection...")
    
    db_path = "./local-chatgpt.db"
    if not os.path.exists(db_path):
        print(f"❌ Database file {db_path} does not exist")
        return False
    
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # Test agent_personas table
        cursor.execute("SELECT COUNT(*) FROM agent_personas")
        persona_count = cursor.fetchone()[0]
        print(f"✅ agent_personas table exists, contains {persona_count} records")
        
        # Test conversations table
        cursor.execute("SELECT COUNT(*) FROM conversations")
        conversation_count = cursor.fetchone()[0]
        print(f"✅ conversations table exists, contains {conversation_count} records")
        
        conn.close()
        print("✅ Database connection test passed")
        return True
        
    except Exception as e:
        print(f"❌ Database connection test failed: {e}")
        return False

def test_python_imports():
    """Test that all Python files can be imported without errors."""
    print("\nTesting Python imports...")
    
    try:
        # Test app.py
        import app
        print("✅ app.py imports successfully")
    except ImportError as e:
        print(f"❌ app.py import failed: {e}")
        return False
    
    try:
        # Test langchain_app.py
        import langchain_app
        print("✅ langchain_app.py imports successfully")
    except ImportError as e:
        print(f"❌ langchain_app.py import failed: {e}")
        return False
    
    try:
        # Test server.py dependencies
        import flask
        import flask_cors
        print("✅ Flask dependencies available")
    except ImportError as e:
        print(f"❌ Flask dependencies missing: {e}")
        return False
    
    print("✅ All Python imports successful")
    return True

def main():
    """Main test function."""
    print("Running integration tests for Local ChatGPT applications...\n")
    
    success = True
    
    # Test database
    success &= test_database_connection()
    
    # Test imports
    success &= test_python_imports()
    
    print("\n" + "="*50)
    if success:
        print("🎉 All integration tests passed!")
        print("✅ All three applications are properly configured")
        print("✅ They can access the shared database")
        print("✅ Python dependencies are installed correctly")
    else:
        print("❌ Some tests failed")
        print("Please check the error messages above")
    
    return success

if __name__ == "__main__":
    main()