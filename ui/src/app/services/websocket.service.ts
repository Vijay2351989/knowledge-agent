import { Injectable } from '@angular/core';
import { BehaviorSubject, Observable, Subject } from 'rxjs';
import { ApiConfigService } from './api-config.service';
import { AgentContextService } from './agent-context.service';

export interface WebSocketMessage {
  id: string;
  type: 'connection' | 'message' | 'disconnection' | 'error' | 'server_rejected';
  clientId: string;
  jobId?: string;
  message: string;
  timestamp: string;
  data?: any;
}

@Injectable({
  providedIn: 'root'
})
export class WebsocketService {
  private socket?: WebSocket;
  private messagesSubject = new Subject<WebSocketMessage>();
  private connectionStatusSubject = new BehaviorSubject<boolean>(false);
  private receivedMessages: WebSocketMessage[] = [];
  private clientId: string='';
  private isInitialized = false;
  private lastReceivedType = ''

  constructor(private apiConfig: ApiConfigService, private agentContextService: AgentContextService) {
   
    
  }


  // Initialize connection - called once at app startup
  initialize(): void {
    const userId = this.agentContextService.getUserId();
    const agentId = this.agentContextService.getAgentId();
    const workspaceId = this.agentContextService.getWorkspaceId();
    
    if (!userId || !agentId || !workspaceId) {
      console.error('Missing required context for WebSocket initialization');
      return;
    }
    
    this.clientId = `${userId}-${agentId}-${workspaceId}`;
    if (this.isInitialized) {
      return;
    }
    this.isInitialized = true;
    this.connect();
  }

  private connect(): void {
    if (this.socket?.readyState === WebSocket.OPEN) {
      return;
    }

    const wsUrl = this.getWebSocketUrl();
    this.socket = new WebSocket(wsUrl);

    this.socket.onopen = (event) => {
      console.log('WebSocket connected:', event);
      this.connectionStatusSubject.next(true);
      const message = this.createMessage('connection', 'Connected to WebSocket server');
      this.addMessage(message);
      this.messagesSubject.next(message);
    };

    this.socket.onmessage = (event) => {
      console.log('WebSocket message received:', event.data);
      const data = JSON.parse(event.data);
      const message = this.createMessage('message', 'Received message from server', data);
      console.log('Received message :', message);
      this.addMessage(message);
      this.messagesSubject.next(message);
    };

    this.socket.onclose = (event) => {
      console.log('WebSocket disconnected:', event);
      this.connectionStatusSubject.next(false);
      const message = this.createMessage('disconnection', 'Disconnected from WebSocket server', 
        { code: event.code, reason: event.reason });
      this.addMessage(message);
      this.messagesSubject.next(message);
      
      // Auto-reconnect after 3 seconds
        setTimeout(() => {
          if (!this.connectionStatusSubject.value) {
            this.connect();
          }
        }, 3000);
    };

    this.socket.onerror = (event) => {
      console.error('WebSocket error:', event);
      const message = this.createMessage('error', 'WebSocket error occurred', event);
      this.addMessage(message);
      this.messagesSubject.next(message);
    };
  }

  private getWebSocketUrl(): string {
    const wsBaseUrl = this.apiConfig.getWsBaseUrl();
    const wsUrl = `${wsBaseUrl}/ws/${this.clientId}`;
    
    if (this.apiConfig.isInIframe()) {
      console.log('🖼️ WebSocket in iframe mode:', wsUrl);
    } else {
      console.log('🌐 WebSocket in normal mode:', wsUrl);
    }
    
    return wsUrl;
  }

  disconnect(): void {
    this.isInitialized = false;
    if (this.socket) {
      this.socket.close();
    }
  }

  send(message: any): void {
    if (this.socket?.readyState === WebSocket.OPEN) {
      this.socket.send(JSON.stringify(message));
      const wsMessage = this.createMessage('message', 'Sent message to server', message);
      this.addMessage(wsMessage);
      this.messagesSubject.next(wsMessage);
    }
  }

  // Observable for components to listen to new messages
  onMessage(): Observable<WebSocketMessage> {
    return this.messagesSubject.asObservable();
  }

  getConnectionStatus(): Observable<boolean> {
    return this.connectionStatusSubject.asObservable();
  }

  getAllMessages(): WebSocketMessage[] {
    return [...this.receivedMessages].reverse();
  }

  clearMessages(): void {
    this.receivedMessages = [];
  }

  getClientId(): string {
    return this.clientId;
  }

  isConnected(): boolean {
    return this.connectionStatusSubject.value;
  }

  private createMessage(type: WebSocketMessage['type'], message: string, data?: any): WebSocketMessage {
    return {
      id: this.generateId(),
      type,
      clientId: this.clientId,
      message,
      timestamp: new Date().toISOString(),
      data
    };
  }

  private addMessage(message: WebSocketMessage): void {
    this.receivedMessages.push(message);
    
    // Keep only last 100 messages
    if (this.receivedMessages.length > 100) {
      this.receivedMessages = this.receivedMessages.slice(-100);
    }
  }

  private generateId(): string {
    return Date.now().toString(36) + Math.random().toString(36).substr(2);
  }
}
