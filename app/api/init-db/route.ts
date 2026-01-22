import { NextRequest, NextResponse } from 'next/server';
import initDb from '@/lib/db';

export async function GET(request: NextRequest) {
  try {
    await initDb();
    return NextResponse.json({ message: 'Database initialized successfully' });
  } catch (error) {
    console.error('Error initializing database:', error);
    return NextResponse.json({ error: 'Failed to initialize database' }, { status: 500 });
  }
}