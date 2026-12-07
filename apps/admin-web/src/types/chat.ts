export interface ChatCriteria {
  yearsMin?: number | null
  skills?: string[]
  education?: string | null
  keywords?: string[]
  semanticQuery?: string | null
}

export interface ChatFollowUp {
  label: string
  text: string
}

export interface ChatMatch {
  id?: number
  resumeId: number
  name?: string | null
  yearsExperience?: number | null
  skills?: string[]
  summary?: string | null
  score: number
  rank?: number
  reason?: string
  hits?: string[]
  misses?: string[]
  highlights?: string[]
}

export interface ChatMessage {
  id: number
  role: 'user' | 'assistant' | string
  content: string
  matches?: ChatMatch[] | null
  criteria?: ChatCriteria | null
  followUps?: ChatFollowUp[] | null
  createdAt?: string
  _progress?: boolean
}

export interface ChatSession {
  id: number
  title: string
  createdAt?: string
  updatedAt?: string
}
