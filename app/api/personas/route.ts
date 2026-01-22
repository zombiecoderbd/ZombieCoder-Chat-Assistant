import { NextRequest, NextResponse } from 'next/server';
import initDb from '@/lib/db';

export async function GET(request: NextRequest) {
  try {
    const db = await initDb();
    const personas = await db.all('SELECT id, name, description, personality, communication_style, interests, language_preference, is_default, created_at, updated_at FROM agent_personas ORDER BY created_at DESC');
    
    return NextResponse.json(personas);
  } catch (error) {
    console.error('Error fetching personas:', error);
    return NextResponse.json({ error: 'Failed to fetch personas' }, { status: 500 });
  }
}

export async function POST(request: NextRequest) {
  try {
    const db = await initDb();
    const personaData = await request.json();
    
    // Insert new persona
    const result = await db.run(
      'INSERT INTO agent_personas (name, description, personality, communication_style, interests, language_preference, is_default) VALUES (?, ?, ?, ?, ?, ?, ?)',
      [
        personaData.name,
        personaData.description || '',
        personaData.personality || 'friendly',
        personaData.communicationStyle || 'balanced',
        JSON.stringify(personaData.interests || []),
        personaData.languagePreference || 'bn',
        0  // By default, new personas are not set as default
      ]
    );
    
    return NextResponse.json({ 
      id: result.lastID,
      message: 'Persona created successfully'
    });
  } catch (error) {
    console.error('Error creating persona:', error);
    return NextResponse.json({ error: 'Failed to create persona' }, { status: 500 });
  }
}

export async function DELETE(request: NextRequest) {
  try {
    const db = await initDb();
    const { searchParams } = new URL(request.url);
    const id = searchParams.get('id');
    
    if (!id) {
      return NextResponse.json({ error: 'Persona ID is required' }, { status: 400 });
    }
    
    await db.run('DELETE FROM agent_personas WHERE id = ?', [id]);
    
    return NextResponse.json({ message: 'Persona deleted successfully' });
  } catch (error) {
    console.error('Error deleting persona:', error);
    return NextResponse.json({ error: 'Failed to delete persona' }, { status: 500 });
  }
}