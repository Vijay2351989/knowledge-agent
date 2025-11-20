import { Injectable } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { Observable, of } from 'rxjs';
import { delay } from 'rxjs/operators';
import { Conversation, ConversationListResponse } from '../models/conversation.model';
import { AgentContextService } from './agent-context.service';
import { ApiConfigService } from './api-config.service';

@Injectable({
  providedIn: 'root'
})
export class ConversationService {
  private readonly API_BASE_URL: string;

  constructor(
    private http: HttpClient,
    private agentContextService: AgentContextService,
    private apiConfig: ApiConfigService
  ) {
    this.API_BASE_URL = `${this.apiConfig.getApiBaseUrl()}/conversations`;
  }

  /**
   * Get user's conversation list
   * Currently returns dummy data of last 10 conversations
   */
  getConversationList(limit: number = 10): Observable<ConversationListResponse> {
    // Get user info from agent context service
    const userId = this.agentContextService.getUserId();
    const workspaceId = this.agentContextService.getWorkspaceId();
    const agentId = this.agentContextService.getAgentId();
    const docsetId = this.agentContextService.getDocsetId();

    if (!userId || !workspaceId || !agentId || !docsetId) {
      return of({
        conversations: [],
        total: 0,
        limit: limit
      });
    }

    // For now, return dummy data
    // In a real application, this would call:
    // this.http.get<ConversationListResponse>(
    //   `${this.API_BASE_URL}?userId=${userId}&workspaceId=${workspaceId}&agentId=${agentId}&docsetId=${docsetId}&limit=${limit}`
    // )
    return of(this.generateDummyConversations(limit)).pipe(
      delay(500) // Simulate network delay
    );
  }

  /**
   * Get a specific conversation by ID
   */
  getConversation(conversationId: string): Observable<Conversation> {
    // For now, return dummy data
    // In a real application, this would call: this.http.get<Conversation>(`${this.API_BASE_URL}/${conversationId}`)
    return of(this.generateDummyConversation(conversationId)).pipe(
      delay(300)
    );
  }

  /**
   * Create a new conversation
   */
  createConversation(title: string, description?: string): Observable<Conversation> {
    // For now, return dummy data
    // In a real application, this would call: this.http.post<Conversation>(this.API_BASE_URL, { title, description })
    const newConversation: Conversation = {
      id: 'conv_' + Date.now(),
      title: title,
      description: description,
      date: 'Just now',
      timestamp: Date.now(),
      messageCount: 0,
      status: 'active'
    };

    return of(newConversation).pipe(
      delay(300)
    );
  }

  /**
   * Delete a conversation
   */
  deleteConversation(conversationId: string): Observable<{ success: boolean }> {
    // For now, return dummy data
    // In a real application, this would call: this.http.delete(`${this.API_BASE_URL}/${conversationId}`)
    return of({ success: true }).pipe(
      delay(300)
    );
  }

  /**
   * Archive a conversation
   */
  archiveConversation(conversationId: string): Observable<Conversation> {
    // For now, return dummy data
    // In a real application, this would call: this.http.patch<Conversation>(`${this.API_BASE_URL}/${conversationId}`, { status: 'archived' })
    return of(this.generateDummyConversation(conversationId, 'archived')).pipe(
      delay(300)
    );
  }

  /**
   * Generate dummy conversations for testing
   */
  private generateDummyConversations(count: number): ConversationListResponse {
    const conversations: Conversation[] = [];
    const titles = [
      'Product installation guide',
      'API Authentication',
      'Troubleshooting authentication',
      'Database configuration',
      'User management system',
      'Payment integration',
      'Email notification setup',
      'Security best practices',
      'Performance optimization',
      'Deployment procedures'
    ];

    const descriptions = [
      'Discussion about product setup and installation',
      'Questions regarding API authentication methods',
      'Troubleshooting common authentication issues',
      'Database configuration and optimization',
      'User management and permissions',
      'Payment gateway integration',
      'Email notification system setup',
      'Security best practices and guidelines',
      'Performance tuning and optimization',
      'Deployment and release procedures'
    ];

    const now = Date.now();
    const dayInMs = 24 * 60 * 60 * 1000;

    for (let i = 0; i < Math.min(count, 10); i++) {
      const daysAgo = i;
      const timestamp = now - (daysAgo * dayInMs);
      // Only the first conversation is active, rest are closed
      const status: 'active' | 'archived' | 'closed' = i === 0 ? 'active' : 'closed';

      conversations.push({
        id: `conv_${i + 1}`,
        title: titles[i],
        description: descriptions[i],
        date: this.getTimeAgo(daysAgo),
        timestamp: timestamp,
        messageCount: Math.floor(Math.random() * 20) + 5,
        lastMessage: `Last message from conversation ${i + 1}...`,
        status: status
      });
    }

    // Sort by timestamp descending (newest first)
    conversations.sort((a, b) => b.timestamp - a.timestamp);

    return {
      conversations: conversations,
      total: conversations.length,
      limit: count
    };
  }

  /**
   * Generate a single dummy conversation
   */
  private generateDummyConversation(
    conversationId: string,
    status: 'active' | 'archived' | 'closed' = 'active'
  ): Conversation {
    const titles = [
      'Product installation guide',
      'API Authentication',
      'Troubleshooting authentication',
      'Database configuration',
      'User management system'
    ];

    const randomIndex = Math.floor(Math.random() * titles.length);
    const now = Date.now();

    return {
      id: conversationId,
      title: titles[randomIndex],
      description: 'Conversation description',
      date: 'Today',
      timestamp: now,
      messageCount: Math.floor(Math.random() * 20) + 5,
      lastMessage: 'Last message in this conversation...',
      status: status
    };
  }

  /**
   * Get time ago string
   */
  private getTimeAgo(daysAgo: number): string {
    if (daysAgo === 0) {
      return 'Today';
    } else if (daysAgo === 1) {
      return 'Yesterday';
    } else if (daysAgo < 7) {
      return `${daysAgo} days ago`;
    } else if (daysAgo < 30) {
      const weeksAgo = Math.floor(daysAgo / 7);
      return `${weeksAgo} week${weeksAgo > 1 ? 's' : ''} ago`;
    } else {
      const monthsAgo = Math.floor(daysAgo / 30);
      return `${monthsAgo} month${monthsAgo > 1 ? 's' : ''} ago`;
    }
  }
}

