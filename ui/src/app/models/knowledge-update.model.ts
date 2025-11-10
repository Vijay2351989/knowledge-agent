export interface KnowledgeUpdate {
  id: string;
  title: string;
  description: string;
  status: 'new' | 'updated';
  date: string;
  timestamp: number;
  category?: string;
  tags?: string[];
}

export interface KnowledgeUpdateListResponse {
  updates: KnowledgeUpdate[];
  total: number;
  limit: number;
}

