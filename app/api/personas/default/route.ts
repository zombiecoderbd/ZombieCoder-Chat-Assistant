import { NextRequest, NextResponse } from 'next/server';
import initDb from '@/lib/db';

export async function PUT(request: NextRequest) {
  try {
    const db = await initDb();
    const { searchParams } = new URL(request.url);
    const id = searchParams.get('id');
    
    if (!id) {
      return NextResponse.json({ error: 'Persona ID is required' }, { status: 400 });
    }

    // First, unset all other personas as default
    await db.run('UPDATE agent_personas SET is_default = 0');

    // Set this persona as default
    await db.run('UPDATE agent_personas SET is_default = 1 WHERE id = ?', [id]);

    return NextResponse.json({ message: 'Default persona updated successfully' });
  } catch (error) {
    console.error('Error setting default persona:', error);
    return NextResponse.json({ error: 'Failed to set default persona' }, { status: 500 });
  }
}