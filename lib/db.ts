import 'server-only';
import sqlite3 from 'sqlite3';
import { open } from 'sqlite';

let dbPromise: Promise<any> | null = null;

export const initDb = async (): Promise<any> => {
  if (dbPromise) {
    return dbPromise;
  }

  dbPromise = open({
    filename: './local-chatgpt.db', // SQLite file location
    driver: sqlite3.Database,
  }).then(async (db: any) => {
    // Create personas table if it doesn't exist
    await db.run(`
      CREATE TABLE IF NOT EXISTS agent_personas (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        description TEXT,
        personality TEXT DEFAULT 'friendly',
        communication_style TEXT DEFAULT 'balanced',
        interests TEXT,
        language_preference TEXT DEFAULT 'bn',
        is_default BOOLEAN DEFAULT 0,
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
      )
    `);
    
    // Check if is_default column exists, if not add it
    try {
      await db.run(`ALTER TABLE agent_personas ADD COLUMN is_default BOOLEAN DEFAULT 0`);
    } catch (err) {
      // Column might already exist, which is fine
    }

    // Create conversations table
    await db.run(`
      CREATE TABLE IF NOT EXISTS conversations (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        session_id TEXT NOT NULL,
        user_message TEXT NOT NULL,
        assistant_response TEXT NOT NULL,
        timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
      )
    `);

    return db;
  });

  return dbPromise;
};

export default initDb;