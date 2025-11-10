export interface ChatMessage {
  id: string;
  type: 'user';
  content: string;
  timestamp: string;
  is_flagged?: boolean;
}

export interface ChatResponse {
  id: string;
  confidence: string;
  content: string;
  timestamp: string;
  is_flagged?: boolean;
}

export interface MessagePair {
  userMessage: ChatMessage;
  botResponse: ChatResponse;
}

export interface ConversationMessagesResponse {
  conversationId: string;
  messagePairs: MessagePair[];
  total: number;
}

