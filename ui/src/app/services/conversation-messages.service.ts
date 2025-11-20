import { Injectable } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { Observable, of } from 'rxjs';
import { delay } from 'rxjs/operators';
import { ApiConfigService } from './api-config.service';
import { ConversationMessagesResponse, MessagePair, ChatMessage, ChatResponse } from '../models/message.model';
import { AgentContextService } from './agent-context.service';

@Injectable({
  providedIn: 'root'
})
export class ConversationMessagesService {
  private readonly API_BASE_URL: string;

  constructor(
    private http: HttpClient,
    private agentContextService: AgentContextService,
    private apiConfig: ApiConfigService
  ) {
    this.API_BASE_URL = `${this.apiConfig.getApiBaseUrl()}/conversations`;
  }

  /**
   * Send a message and get assistant response
   * @param message - The user message to send
   * @param conversationId - The conversation ID where the message is being sent (optional for new conversations)
   */
  sendMessage(message: string, conversationId?: string): Observable<ChatResponse> {
    const userId = this.agentContextService.getUserId();
    const workspaceId = this.agentContextService.getWorkspaceId();
    const agentId = this.agentContextService.getAgentId();
    const docsetId = this.agentContextService.getDocsetId();

    if (!userId || !workspaceId || !agentId || !docsetId) {
      return of({
        id: 'error',
        confidence: 'Error',
        content: 'Unable to send message. Missing required information.',
        timestamp: new Date().toLocaleTimeString('en-US', { hour: '2-digit', minute: '2-digit', hour12: false })
      });
    }

    const payload = {
      message: message,
      conversationId: conversationId || null,
      userId: userId,
      workspaceId: workspaceId,
      agentId: agentId,
      docsetId: docsetId
    };

    // For now, return dummy data
    // In a real application, this would call:
    // this.http.post<ChatResponse>(
    //   `${this.API_BASE_URL}/${conversationId}/messages/send`,
    //   payload
    // )
    return of(this.generateDummyResponse(message)).pipe(
      delay(1000) // Simulate network delay
    );
  }

  /**
   * Get all message pairs for a specific conversation
   * Currently returns dummy data of last 10 message pairs
   */
  getConversationMessages(conversationId: string, limit: number = 10): Observable<ConversationMessagesResponse> {
    const userId = this.agentContextService.getUserId();
    const workspaceId = this.agentContextService.getWorkspaceId();
    const agentId = this.agentContextService.getAgentId();
    const docsetId = this.agentContextService.getDocsetId();

    if (!userId || !workspaceId || !agentId || !docsetId || !conversationId) {
      return of({
        conversationId: conversationId,
        messagePairs: [],
        total: 0
      });
    }

    // For now, return dummy data
    // In a real application, this would call:
    // this.http.get<ConversationMessagesResponse>(
    //   `${this.API_BASE_URL}/${conversationId}/messages?userId=${userId}&workspaceId=${workspaceId}&agentId=${agentId}&docsetName=${docsetName}&limit=${limit}`
    // )
    return of(this.generateDummyMessagePairs(conversationId, limit)).pipe(
      delay(500) // Simulate network delay
    );
  }

  /**
   * Generate dummy response for a message
   */
  private generateDummyResponse(message: string): ChatResponse {
    const mockResponses = [
      'To reset your password, visit the login page and click "Forgot Password". Follow the instructions sent to your registered email address.',
      'The employee handbook is available in the HR portal under "Resources" section. You can also request a printed copy from HR.',
      'Our remote work policy allows employees to work from home up to 3 days per week. Please coordinate with your manager.',
      'To request time off, submit a request through the HR portal at least 2 weeks in advance. Your manager will review and approve.',
      'Our office hours are 9 AM to 5 PM, Monday through Friday. Flexible hours are available with manager approval.',
      'Submit expense reports through the Finance portal within 30 days of the expense. Attach all receipts and get manager approval.',
      'We offer 20 days of paid vacation per year, plus 10 company holidays. Vacation days can be carried over up to 5 days.',
      'VPN access is available through the IT portal. Download the VPN client and follow the setup instructions provided.',
      'Business casual dress code applies. No jeans, t-shirts with graphics, or athletic wear. Comfortable shoes are recommended.',
      'Use the Meeting Room Booking system in the HR portal. Rooms are available on a first-come, first-served basis.'
    ];

    const randomIndex = Math.floor(Math.random() * mockResponses.length);
    return {
      id: `msg_${Date.now()}`,
      confidence: this.getRandomConfidence(),
      content: mockResponses[randomIndex],
      timestamp: new Date().toLocaleTimeString('en-US', { hour: '2-digit', minute: '2-digit', hour12: false })
    };
  }

  /**
   * Generate dummy message pairs for testing
   */
  private generateDummyMessagePairs(conversationId: string, count: number): ConversationMessagesResponse {
    const pairs: MessagePair[] = [];
    const mockQuestions = [
      'How do I reset my password?',
      'Where can I find the employee handbook?',
      'What is our remote work policy?',
      'How to request time off?',
      'What are the office hours?',
      'How do I submit an expense report?',
      'What is the company vacation policy?',
      'How do I access the VPN?',
      'What is the dress code?',
      'How do I book a meeting room?'
    ];

    const mockResponses = [
      'To reset your password, visit the login page and click "Forgot Password". Follow the instructions sent to your registered email address.',
      'The employee handbook is available in the HR portal under "Resources" section. You can also request a printed copy from HR.',
      'Our remote work policy allows employees to work from home up to 3 days per week. Please coordinate with your manager.',
      'To request time off, submit a request through the HR portal at least 2 weeks in advance. Your manager will review and approve.',
      'Our office hours are 9 AM to 5 PM, Monday through Friday. Flexible hours are available with manager approval.',
      'Submit expense reports through the Finance portal within 30 days of the expense. Attach all receipts and get manager approval.',
      'We offer 20 days of paid vacation per year, plus 10 company holidays. Vacation days can be carried over up to 5 days.',
      'VPN access is available through the IT portal. Download the VPN client and follow the setup instructions provided.',
      'Business casual dress code applies. No jeans, t-shirts with graphics, or athletic wear. Comfortable shoes are recommended.',
      'Use the Meeting Room Booking system in the HR portal. Rooms are available on a first-come, first-served basis.'
    ];

    for (let i = 0; i < Math.min(count, 10); i++) {
      const userMsg: ChatMessage = {
        id: `msg_${i * 2 + 1}`,
        type: 'user',
        content: mockQuestions[i % mockQuestions.length],
        timestamp: this.getTimeAgo(count - i),
        is_flagged: Math.random() > 0.7 // 30% chance of being flagged
      };

      const botResponse: ChatResponse = {
        id: `msg_${i * 2 + 2}`,
        confidence: this.getRandomConfidence(),
        content: mockResponses[i % mockResponses.length],
        timestamp: this.getTimeAgo(count - i),
        is_flagged: Math.random() > 0.8 // 20% chance of being flagged
      };

      pairs.push({
        userMessage: userMsg,
        botResponse: botResponse
      });
    }

    return {
      conversationId: conversationId,
      messagePairs: pairs,
      total: pairs.length
    };
  }

  /**
   * Get random confidence level
   */
  private getRandomConfidence(): string {
    const confidenceLevels = [
      'High Confidence (95%)',
      'High Confidence (92%)',
      'Medium Confidence (75%)',
      'Medium Confidence (68%)',
      'Low Confidence (59%)',
      'Low Confidence (52%)'
    ];
    return confidenceLevels[Math.floor(Math.random() * confidenceLevels.length)];
  }

  /**
   * Get time ago string
   */
  private getTimeAgo(minutesAgo: number): string {
    const now = new Date();
    const time = new Date(now.getTime() - minutesAgo * 60000);
    return time.toLocaleTimeString('en-US', { hour: '2-digit', minute: '2-digit', hour12: false });
  }
}

