export interface Conversation {
  id: string;
  title: string;
  description?: string;
  date: string;
  timestamp: number;
  messageCount: number;
  lastMessage?: string;
  status: 'active' | 'archived' | 'closed';
}

export interface ConversationListResponse {
  conversations: Conversation[];
  total: number;
  limit: number;
}

