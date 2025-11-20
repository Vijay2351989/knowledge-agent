import { Component, OnInit, OnDestroy } from '@angular/core';
import { WebsocketService, WebSocketMessage } from '../../services/websocket.service';
import { Subscription } from 'rxjs';

@Component({
  selector: 'app-websocket',
  templateUrl: './websocket.component.html',
  styleUrls: ['./websocket.component.scss']
})
export class WebsocketComponent implements OnInit, OnDestroy {
  messages: WebSocketMessage[] = [];
  isConnected = false;
  clientId = '';
  private subscriptions: Subscription[] = [];

  constructor(private websocketService: WebsocketService) {}

  ngOnInit() {
    this.clientId = this.websocketService.getClientId();
    
    // Load existing messages
    this.messages = this.websocketService.getAllMessages();

    // Subscribe to connection status
    const statusSub = this.websocketService.getConnectionStatus().subscribe(
      status => this.isConnected = status
    );
    this.subscriptions.push(statusSub);

    // Subscribe to new messages
    const messageSub = this.websocketService.onMessage().subscribe(
      message => {
        console.log('Component received new message:', message);
        // Refresh the entire message list to maintain order
        this.messages = this.websocketService.getAllMessages();
      }
    );
    this.subscriptions.push(messageSub);
  }

  ngOnDestroy() {
    this.subscriptions.forEach(sub => sub.unsubscribe());
    // Don't disconnect here - let app-level service manage connection
  }

  sendTestMessage() {
    if (this.isConnected) {
      const testMessage = {
        job_id: 'test_' + Date.now(),
        message: 'Test message from WebSocket Component',
        timestamp: new Date().toISOString(),
        type: 'test'
      };
      this.websocketService.send(testMessage);
    }
  }

  refreshMessages() {
    this.messages = this.websocketService.getAllMessages();
  }

  clearMessages() {
    this.websocketService.clearMessages();
    this.messages = [];
  }

  reconnect() {
    this.websocketService.disconnect();
    setTimeout(() => {
      this.websocketService.initialize();
    }, 1000);
  }

  getMessageTypeClass(type: string): string {
    switch (type) {
      case 'connection': return 'message-connection';
      case 'disconnection': return 'message-disconnection';
      case 'message': return 'message-data';
      case 'error': return 'message-error';
      default: return 'message-default';
    }
  }

  trackByMessageId(index: number, message: WebSocketMessage): string {
    return message.id;
  }
}
