'use client'

import { useState, useEffect } from 'react'
import { Dialog, DialogContent, DialogHeader, DialogTitle, DialogTrigger } from '@/components/ui/dialog'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { Label } from '@/components/ui/label'
import { Textarea } from '@/components/ui/textarea'
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select'
import { Badge } from '@/components/ui/badge'
import { Settings } from 'lucide-react'
interface Persona {
  id: string
  name: string
  description: string
  personality: string
  communicationStyle: string
  interests: string[]
  languagePreference: string
  is_default?: boolean
}

// Type for raw database response where interests is stored as JSON string
interface RawPersona {
  id: string
  name: string
  description: string
  personality: string
  communication_style: string
  interests: string
  language_preference: string
  is_default?: boolean
}

interface SettingsDialogProps {
  children: React.ReactNode
  onSave?: (persona: Persona) => void
  onSelect?: (personaId: string) => void
  selectedModel?: string
  onModelChange?: (model: string) => void
  availableModels?: string[]
}

export function SettingsDialog({ children, onSave, onSelect, selectedModel, onModelChange, availableModels }: SettingsDialogProps) {
  const [isOpen, setIsOpen] = useState(false)
  const [personas, setPersonas] = useState<Persona[]>([])
  const [currentPersona, setCurrentPersona] = useState<Omit<Persona, 'id'>>({
    name: '',
    description: '',
    personality: 'friendly',
    communicationStyle: 'balanced',
    interests: [],
    languagePreference: 'bn',
  })
  const [interestInput, setInterestInput] = useState('')

  // Load personas from API on mount
  useEffect(() => {
    loadPersonas()
  }, [])

  const loadPersonas = async () => {
    try {
      const response = await fetch('/api/personas')
      if (response.ok) {
        const rawData: RawPersona[] = await response.json()
        // Transform raw data to match Persona interface
        const transformedPersonas: Persona[] = rawData.map(persona => ({
          id: persona.id,
          name: persona.name,
          description: persona.description,
          personality: persona.personality,
          communicationStyle: persona.communication_style,
          interests: JSON.parse(persona.interests || '[]'),
          languagePreference: persona.language_preference,
          is_default: persona.is_default
        }))
        setPersonas(transformedPersonas)
      }
    } catch (error) {
      console.error('Error loading personas:', error)
    }
  }

  const savePersonas = (updatedPersonas: Persona[]) => {
    setPersonas(updatedPersonas)
  }

  const handleInputChange = (field: keyof Omit<Persona, 'id'>, value: any) => {
    setCurrentPersona(prev => ({
      ...prev,
      [field]: value
    }))
  }

  const handleAddInterest = () => {
    if (interestInput.trim() && !currentPersona.interests.includes(interestInput.trim())) {
      setCurrentPersona(prev => ({
        ...prev,
        interests: [...prev.interests, interestInput.trim()]
      }))
      setInterestInput('')
    }
  }

  const handleRemoveInterest = (index: number) => {
    setCurrentPersona(prev => ({
      ...prev,
      interests: prev.interests.filter((_, i) => i !== index)
    }))
  }

  const handleSavePersona = async () => {
    try {
      const response = await fetch('/api/personas', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(currentPersona),
      })
      
      if (response.ok) {
        const result = await response.json()
        const newPersona: Persona = {
          ...currentPersona,
          id: result.id.toString(),
        }
        
        // Reload personas to include the new one
        loadPersonas()
        
        if (onSave) {
          onSave(newPersona)
        }
        
        // Reset form
        setCurrentPersona({
          name: '',
          description: '',
          personality: 'friendly',
          communicationStyle: 'balanced',
          interests: [],
          languagePreference: 'bn',
        })
        
        setIsOpen(false)
      } else {
        console.error('Failed to save persona')
      }
    } catch (error) {
      console.error('Error saving persona:', error)
    }
  }

  const handleDeletePersona = async (id: string) => {
    try {
      const response = await fetch(`/api/personas?id=${id}`, {
        method: 'DELETE',
      })
      
      if (response.ok) {
        // Remove the persona from local state and reload personas
        setPersonas(prev => prev.filter(persona => persona.id !== id));
        
        // Also remove from localStorage if it was selected
        if (localStorage.getItem('selectedPersonaId') === id) {
          localStorage.removeItem('selectedPersonaId');
          if (onSelect) onSelect('');
        }
      } else {
        console.error('Failed to delete persona')
      }
    } catch (error) {
      console.error('Error deleting persona:', error)
    }
  }

  return (
    <Dialog open={isOpen} onOpenChange={setIsOpen}>
      <DialogTrigger asChild>
        {children}
      </DialogTrigger>
      <DialogContent className="max-w-2xl max-h-[90vh] overflow-y-auto">
        <DialogHeader>
          <DialogTitle className="text-lg font-bold text-center">Agent Persona Settings</DialogTitle>
        </DialogHeader>
        
        {/* ZombieCoder Branding */}
        <div className="bg-gradient-to-r from-blue-50 to-purple-50 dark:from-blue-950 dark:to-purple-950 rounded-lg p-4 mb-4 border border-blue-200 dark:border-blue-800">
          <div className="text-center">
            <h3 className="text-xl font-bold text-blue-800 dark:text-blue-200 mb-1">ZombieCoder</h3>
            <p className="text-sm text-blue-600 dark:text-blue-300 mb-2">যেখানে কোড ও কথা বলে</p>
            <div className="text-xs text-gray-600 dark:text-gray-400">
              <p>Developed by Sahon Srabon</p>
              <p>Developer Zone • Dhaka, Bangladesh</p>
            </div>
          </div>
        </div>
        
        {/* Model Selection */}
        {/* Model Selection and Personas side by side */}
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6 mb-6">
          {/* AI Model Section */}
          <div className="space-y-4">
            <div>
              <Label className="text-sm font-medium mb-2 block">AI Model</Label>
              <select 
                value={selectedModel || 'qwen2.5-coder:1.5b'}
                onChange={(e) => onModelChange && onModelChange(e.target.value)}
                className="w-full rounded-md border border-input bg-background px-3 py-2 text-sm ring-offset-background file:border-0 file:bg-transparent file:text-sm file:font-medium placeholder:text-muted-foreground focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring focus-visible:ring-offset-2 disabled:cursor-not-allowed disabled:opacity-50 h-10"
              >
                {(availableModels || [
                  'qwen2.5-coder:1.5b',
                  'llama3.2:3b',
                  'mistral:7b',
                  'phi3:3.8b'
                ]).map((model) => (
                  <option key={model} value={model}>
                    {model.includes(':') ? `${model.split(':')[0]} (${model.split(':')[1]})` : model}
                  </option>
                ))}
              </select>
            </div>
            
            <div className="text-xs text-muted-foreground bg-gray-50 dark:bg-gray-800 p-2 rounded">
              I am an AI designed for rapid code solutions and secure, ethical operation. I do not have a physical presence or corporate affiliation. However, if you ask me who "brother" refers to, it could be someone else in your life related to coding or technology. The name of the capital city of Bangladesh is Dhaka.
            </div>
          </div>
          
          {/* Persona Section */}
          <div className="space-y-4">
            <h3 className="font-semibold text-sm">Active Persona</h3>
            
            <div className="space-y-4">
              <div>
                <Label htmlFor="name" className="text-sm">Persona Name</Label>
                <Input
                  id="name"
                  value={currentPersona.name}
                  onChange={(e) => handleInputChange('name', e.target.value)}
                  placeholder="e.g., Helpful Assistant"
                  className="text-sm"
                />
              </div>
              
              <div>
                <Label htmlFor="description" className="text-sm">Description</Label>
                <Textarea
                  id="description"
                  value={currentPersona.description}
                  onChange={(e) => handleInputChange('description', e.target.value)}
                  placeholder="Describe the persona's purpose and characteristics"
                  rows={2}
                  className="text-sm"
                />
              </div>
              
              <div className="flex flex-wrap gap-2">
                <div className="flex-1 min-w-[120px]">
                  <Label className="text-sm">Personality</Label>
                  <Select 
                    value={currentPersona.personality} 
                    onValueChange={(value) => handleInputChange('personality', value)}
                  >
                    <SelectTrigger className="text-sm">
                      <SelectValue />
                    </SelectTrigger>
                    <SelectContent>
                      <SelectItem value="friendly">Friendly</SelectItem>
                      <SelectItem value="professional">Professional</SelectItem>
                      <SelectItem value="humorous">Humorous</SelectItem>
                      <SelectItem value="knowledgeable">Knowledgeable</SelectItem>
                    </SelectContent>
                  </Select>
                </div>
                
                <div className="flex-1 min-w-[120px]">
                  <Label className="text-sm">Style</Label>
                  <Select 
                    value={currentPersona.communicationStyle} 
                    onValueChange={(value) => handleInputChange('communicationStyle', value)}
                  >
                    <SelectTrigger className="text-sm">
                      <SelectValue />
                    </SelectTrigger>
                    <SelectContent>
                      <SelectItem value="formal">Formal</SelectItem>
                      <SelectItem value="casual">Casual</SelectItem>
                      <SelectItem value="balanced">Balanced</SelectItem>
                    </SelectContent>
                  </Select>
                </div>
                
                <div className="flex-1 min-w-[120px]">
                  <Label className="text-sm">Language</Label>
                  <Select 
                    value={currentPersona.languagePreference} 
                    onValueChange={(value) => handleInputChange('languagePreference', value)}
                  >
                    <SelectTrigger className="text-sm">
                      <SelectValue />
                    </SelectTrigger>
                    <SelectContent>
                      <SelectItem value="bn">Bengali</SelectItem>
                      <SelectItem value="en">English</SelectItem>
                      <SelectItem value="mixed">Mixed</SelectItem>
                    </SelectContent>
                  </Select>
                </div>
              </div>
              
              <div>
                <Label htmlFor="interest" className="text-sm">Interests</Label>
                <div className="flex gap-1">
                  <Input
                    id="interest"
                    value={interestInput}
                    onChange={(e) => setInterestInput(e.target.value)}
                    placeholder="Add interest"
                    onKeyDown={(e) => e.key === 'Enter' && handleAddInterest()}
                    className="text-sm"
                  />
                  <Button type="button" size="sm" onClick={handleAddInterest}>+</Button>
                </div>
                
                <div className="flex flex-wrap gap-1 mt-1">
                  {currentPersona.interests.map((interest, index) => (
                    <Badge key={index} variant="secondary" className="text-xs flex items-center gap-1">
                      {interest}
                      <button 
                        type="button" 
                        onClick={() => handleRemoveInterest(index)}
                        className="ml-1 text-destructive hover:text-destructive/80"
                      >
                        ×
                      </button>
                    </Badge>
                  ))}
                </div>
              </div>
              
              <Button onClick={handleSavePersona} size="sm" className="w-full">
                Save Persona
              </Button>
            </div>
          </div>
        </div>
        
        {/* Saved Personas Section */}
        <div className="space-y-4">
          <div className="flex justify-between items-center">
            <h3 className="font-semibold text-sm">Saved Personas</h3>
            <Button 
              size="sm" 
              variant="outline"
              onClick={() => {
                localStorage.removeItem('selectedPersonaId');
                if (onSelect) onSelect('');
              }}
            >
              Clear Selection
            </Button>
          </div>
          
          <div className="space-y-3 max-h-60 overflow-y-auto pr-2">
            {personas.length === 0 ? (
              <p className="text-muted-foreground text-sm">No personas saved yet.</p>
            ) : (
              personas.map((persona) => {
                const isSelected = localStorage.getItem('selectedPersonaId') === persona.id;
                const isDefault = persona.is_default;
                return (
                <div key={persona.id} className={`border rounded-lg p-3 ${isSelected ? 'ring-2 ring-primary' : ''}`}>
                  <div className="flex justify-between items-start">
                    <div className="flex items-start gap-2">
                      <input
                        type="radio"
                        name="selectedPersona"
                        checked={isSelected}
                        onChange={async () => {
                          localStorage.setItem('selectedPersonaId', persona.id);
                          if (onSelect) onSelect(persona.id);
                        }}
                        className="mt-1"
                      />
                      <div>
                        <div className="flex items-center gap-2">
                          <h4 className="font-medium text-sm">{persona.name}</h4>
                          {isDefault && <Badge variant="secondary" className="text-xs">Default</Badge>}
                        </div>
                        <p className="text-xs text-muted-foreground mt-1">{persona.description}</p>
                      </div>
                    </div>
                    <div className="flex gap-1">
                      <Button 
                        size="sm" 
                        variant="outline"
                        onClick={async () => {
                          try {
                            const response = await fetch(`/api/personas/default?id=${persona.id}`, {
                              method: 'PUT',
                            });
                            
                            if (response.ok) {
                              // Reload personas to update the default status
                              loadPersonas();
                            } else {
                              console.error('Failed to set default persona');
                            }
                          } catch (error) {
                            console.error('Error setting default persona:', error);
                          }
                        }}
                      >
                        Make Default
                      </Button>
                      <Button 
                        size="sm" 
                        variant="destructive" 
                        onClick={() => handleDeletePersona(persona.id)}
                      >
                        Delete
                      </Button>
                    </div>
                  </div>
                  <div className="flex flex-wrap gap-1 mt-2">
                    <Badge variant="outline" className="text-xs">{persona.personality}</Badge>
                    <Badge variant="outline" className="text-xs">{persona.communicationStyle}</Badge>
                    <Badge variant="outline" className="text-xs">{persona.languagePreference}</Badge>
                  </div>
                  {persona.interests && persona.interests.length > 0 && (
                    <div className="mt-2">
                      <p className="text-xs text-muted-foreground">Interests:</p>
                      <div className="flex flex-wrap gap-1 mt-1">
                        {persona.interests.map((interest: string, index: number) => (
                          <Badge key={index} variant="outline" className="text-xs">{interest}</Badge>
                        ))}
                      </div>
                    </div>
                  )}
                </div>
                )})
            )}
          </div>
        </div>
      </DialogContent>
    </Dialog>
  )
}