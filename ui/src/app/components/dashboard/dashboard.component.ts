import { Component, OnInit, OnDestroy, ViewChild } from '@angular/core';
import { Subscription } from 'rxjs';
import { AgentContextService } from '../../services/agent-context.service';
import { WebsocketService } from '../../services/websocket.service';
import { MainContentComponent } from '../main-content/main-content.component';
import { SidebarLeftComponent } from '../sidebar-left/sidebar-left.component';
import { Conversation } from 'src/app/models/conversation.model';
import { KnowledgeUpdate } from 'src/app/models/knowledge-update.model';
import { Router } from '@angular/router';
import { ConversationService } from '../../services/conversation.service';
import { KnowledgeUpdateService } from '../../services/knowledge-update.service';

@Component({
  selector: 'app-dashboard',
  templateUrl: './dashboard.component.html',
  styleUrls: ['./dashboard.component.scss']
})
export class DashboardComponent implements OnInit, OnDestroy {
  @ViewChild(MainContentComponent) mainContent!: MainContentComponent;
  @ViewChild(SidebarLeftComponent) sidebarLeft!: SidebarLeftComponent;

  activeTab = 'home';
  isLibrarian: boolean = false;
  contextAvailable = false;
  websocketConnected = false;
  conversations: Conversation[] = [];
  knowledgeUpdates: KnowledgeUpdate[] = [];
  private contextSubscription?: Subscription;
  private websocketSubscription?: Subscription;

  tabs = [
    { id: 'home', label: 'Home' },
    { id: 'documents', label: 'Documents' },
    { id: 'analyzer', label: 'Question Analyser' },
    { id: 'answers', label: 'Answer Management' },
    { id: 'settings', label: 'Settings' }
  ];

  constructor(
    private agentContextService: AgentContextService,
    private router: Router,
    private conversationService: ConversationService,
    private knowledgeUpdateService: KnowledgeUpdateService,
    private websocketService: WebsocketService
  ) {
    this.isLibrarian = this.agentContextService.isLibrarian();
  }

  ngOnInit(): void {
    // Subscribe to context changes
    this.contextSubscription = this.agentContextService.context$.subscribe(context => {
      this.checkContextAvailability(context);
      this.isLibrarian = this.agentContextService.isLibrarian();
      if (this.websocketConnected && this.contextAvailable) {
        this.loadDashboardData();
      }
    });

    // Subscribe to WebSocket connection status
    this.websocketSubscription = this.websocketService.getConnectionStatus().subscribe(status => {
      this.websocketConnected = status;
      
      if (this.websocketConnected && this.contextAvailable) {
        this.loadDashboardData();
      }
    });
    this.checkContextAvailability(this.agentContextService.getContext());
    this.initializeWebSocketConnection();

  }

  ngOnDestroy(): void {
    if (this.contextSubscription) {
      this.contextSubscription.unsubscribe();
    }
    if (this.websocketSubscription) {
      this.websocketSubscription.unsubscribe();
    }
    //this.websocketService.disconnect();
  }

  private checkContextAvailability(context: any): void {
    this.contextAvailable = !!(
      context?.userId &&
      context?.workspaceId &&
      context?.agentId &&
      context?.docsetId &&
      context?.role &&
      context?.invokerUrl &&
      context?.serviceApiKey
    );
  }

  private initializeWebSocketConnection(): void {
    const context = this.agentContextService.getContext();
    if (context) {
      this.websocketService.initialize();
    }
  }

  private loadDashboardData(): void {
    // Load conversations
    this.conversationService.getConversationList(5).subscribe({
      next: (response: { conversations: Conversation[] }) => {
        this.conversations = response.conversations;
      },
      error: (error) => {
        console.error('Error loading conversations:', error);
      }
    });

    // Load knowledge updates
    this.knowledgeUpdateService.getKnowledgeUpdatesList(5).subscribe({
      next: (response: { updates: KnowledgeUpdate[] }) => {
        this.knowledgeUpdates = response.updates;
      },
      error: (error) => {
        console.error('Error loading knowledge updates:', error);
      }
    });
  }

  setActiveTab(tabId: string) {
    this.activeTab = tabId;
  }

  onStartNewChat() {
    if (this.mainContent) {
      this.mainContent.startNewChatView();
    }
  }

  onSelectConversation(conversation: any) {
    if (this.mainContent) {
      this.mainContent.openConversation(conversation);
    }
  }

  onGoToWelcome() {
    if (this.mainContent) {
      this.mainContent.backToWelcome();
    }
  }

  addConversationToSidebar(conversation: any) {
    if (this.sidebarLeft) {
      this.sidebarLeft.addAndSelectConversation(conversation);
    }
  }

  goToWebSocket() {
    this.router.navigate(['/websocket']);
  }
}

