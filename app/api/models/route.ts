import { NextRequest, NextResponse } from 'next/server';
import { Ollama } from 'ollama';

// Function to get available models from Ollama
async function getAvailableModels(): Promise<string[]> {
  try {
    // First try to get models from Ollama API
    const ollama = new Ollama({ host: 'http://localhost:11434' });
    const response = await ollama.list();
    
    // Extract model names from the response
    const models = response.models.map(model => model.name);
    
    // If successful and models found, return them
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