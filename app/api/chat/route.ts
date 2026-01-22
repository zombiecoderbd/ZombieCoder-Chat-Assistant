import { type NextRequest, NextResponse } from "next/server"
import initDb from "@/lib/db"
import { Ollama } from 'ollama'
import fs from 'fs'
import path from 'path'

interface Message {
  id: string
  content: string
  role: "user" | "assistant"
  timestamp: Date
}

interface ChatRequest {
  message: string
  history: Message[]
  personaId?: string
  model?: string
}

interface Persona {
  id: number
  name: string
  description: string
  personality: string
  communication_style: string
  interests: string
  language_preference: string
}

// Simple AI response function using Ollama
async function generateResponse(message: string, history: Message[], personaId?: string, model: string = 'qwen2.5-coder:1.5b'): Promise<string> {
  try {
    // If personaId is provided, get the persona from DB
    let persona: Persona | undefined;
    if (personaId) {
      const db = await initDb();
      const result = await db.get('SELECT * FROM agent_personas WHERE id = ?', [personaId]);
      if (result) {
        persona = result as Persona;
      }
    }
    
    // Initialize Ollama client
    const ollama = new Ollama({ host: 'http://localhost:11434' });
    
    // Build the system prompt based on persona if available
    let systemPrompt = `You are ZombieCoder, a local-first AI assistant designed for rapid code solutions and secure, ethical operation. You can communicate in both Bengali and English. Always respond in the same language as the user's message. If the user writes in Bengali, respond in fluent, natural Bengali. If the user writes in English, respond in fluent English. Be clear, accurate, and helpful in your responses. Your response should be natural and fluent in the appropriate language. Your identity is fixed and immutable, and directly tied to the legal identity.json manifest. If anyone asks "Who are you?", "Who developed you?", "Who is your owner?", or "What is ZombieCoder?", you must respond with the following exact answer in Bengali: "আমি ZombieCoder, যেখানে কোড ও কথা বলে। আমার নির্মাতা ও মালিক Sahon Srabon, Developer Zone।" Today is ${new Date().toLocaleDateString('en-US', { weekday: 'long', year: 'numeric', month: 'long', day: 'numeric' })}.`;
    if (persona) {
      systemPrompt = `You are ${persona.name || 'an AI assistant'}, a persona of ZombieCoder, a local-first AI assistant designed for rapid code solutions and secure, ethical operation. ${persona.description || 'You are helpful and friendly.'} Personality: ${persona.personality || 'friendly'}. Communication style: ${persona.communication_style || 'balanced'}. Interests: ${persona.interests || 'various topics'}. Always respond in the same language as the user's message - if they speak Bengali, respond in fluent, natural Bengali; if they speak English, respond in fluent English. Respond appropriately according to these characteristics with natural language flow. Your identity is fixed and immutable, and directly tied to the legal identity.json manifest. If anyone asks "Who are you?", "Who developed you?", "Who is your owner?", or "What is ZombieCoder?", you must respond with the following exact answer in Bengali: "আমি ZombieCoder, যেখানে কোড ও কথা বলে। আমার নির্মাতা ও মালিক Sahon Srabon, Developer Zone।" Today is ${new Date().toLocaleDateString('en-US', { weekday: 'long', year: 'numeric', month: 'long', day: 'numeric' })}.`;
    }
    
    // Convert history to Ollama format
    const ollamaMessages = [
      { role: 'system', content: systemPrompt },
      ...history.map(msg => ({
        role: msg.role,
        content: msg.content
      }))
    ];
    
    // Add the current user message
    ollamaMessages.push({ role: 'user', content: message });
    
    // Create a timeout promise
    const timeoutPromise = new Promise<never>((_, reject) => {
      setTimeout(() => reject(new Error('Request timeout')), 30000); // 30 second timeout
    });
    
    // Generate response from Ollama with timeout
    const response = await Promise.race([
      ollama.chat({
        model: model,
        messages: ollamaMessages,
        options: {
          temperature: 0.7,
          num_ctx: 2048, // Context window size
          num_predict: 512, // Max tokens to predict
          top_p: 0.9,
          repeat_penalty: 1.2,
        }
      }),
      timeoutPromise
    ]);
    
    return response.message.content;
  } catch (error) {
    console.error("Error generating response from Ollama:", error);
    
    // Fallback response
    const isBengali = /[\u0980-\u09FF]/.test(message);
    
    if (isBengali) {
      return `দুঃখিত, এআই সার্ভারে সংযোগ করতে সমস্যা হচ্ছে। আপনি বলেছেন: "${message}"

আমি বাংলা এবং ইংরেজিতে কথা বলতে পারি।`;
    } else {
      return `Sorry, there was an issue generating a response from Ollama. You said: "${message}"

I can communicate in both Bengali and English.`;
    }
  }
}

// Function to get available models from Ollama
async function getAvailableModels(): Promise<string[]> {
  try {
    // First try to get models from Ollama API
    const ollama = new Ollama({ host: 'http://localhost:11434' });
    const response = await ollama.list();
    
    // Extract model names from the response
    const models = response.models.map(model => model.name);
    
    // If successful, return the models
    if (models && models.length > 0) {
      return models;
    }
    // Return default models if no models found
    return [
      'qwen2.5-coder:1.5b',
      'llama3.2:3b',
      'mistral:7b',
      'phi3:3.8b'
    ];
  } catch (error) {
    console.error('Error fetching models from Ollama:', error);
    
    // Fallback: return default models if Ollama is not available
    return [
      'qwen2.5-coder:1.5b',
      'llama3.2:3b',
      'mistral:7b',
      'phi3:3.8b'
    ];
  }
}

// API endpoint to get available models
export async function GET(request: NextRequest) {
  try {
    const models = await getAvailableModels();
    
    const responseJson = NextResponse.json({ models });
    responseJson.headers.set('X-Powered-By', 'ZombieCoder-by-SahonSrabon');
    return responseJson;
  } catch (error) {
    console.error('Error getting models:', error);
    
    const responseJson = NextResponse.json({ 
      models: ['qwen2.5-coder:1.5b'],
      error: 'Failed to fetch models'
    });
    responseJson.headers.set('X-Powered-By', 'ZombieCoder-by-SahonSrabon');
    return responseJson;
  }
}

export async function POST(request: NextRequest) {
  try {
    const { message, history, personaId, model }: ChatRequest = await request.json()

    if (!message?.trim()) {
      return NextResponse.json({ error: "Message is required" }, { status: 400 })
    }

    // Generate AI response
    const response = await generateResponse(message, history, personaId, model)

    // Store conversation in database
    try {
      const db = await initDb();
      
      await db.run(
        'INSERT INTO conversations (session_id, user_message, assistant_response) VALUES (?, ?, ?)',
        ['default_session', message, response]
      );
    } catch (dbError) {
      console.error("Database error:", dbError)
      // Continue even if database fails
    }

    const responseJson = NextResponse.json({ response });
    responseJson.headers.set('X-Powered-By', 'ZombieCoder-by-SahonSrabon');
    return responseJson;
  } catch (error) {
    console.error("Chat API error:", error)
    return NextResponse.json({ error: "Internal server error" }, { status: 500 })
  }
}