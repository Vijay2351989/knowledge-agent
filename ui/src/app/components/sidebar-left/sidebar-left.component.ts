import { Component, Output, EventEmitter, OnInit, ViewChild, ElementRef } from '@angular/core';
import { ConversationService } from '../../services/conversation.service';
import { KnowledgeUpdateService } from '../../services/knowledge-update.service';
import { Conversation } from '../../models/conversation.model';
import { KnowledgeUpdate } from '../../models/knowledge-update.model';

@Component({
  selector: 'app-sidebar-left',
  templateUrl: './sidebar-left.component.html',
  styleUrls: ['./sidebar-left.component.scss']
})
export class SidebarLeftComponent implements OnInit {
  @Output() startNewChat = new EventEmitter<void>();
  @Output() selectConversation = new EventEmitter<Conversation>();
  @Output() goToWelcome = new EventEmitter<void>();
  @ViewChild('conversationsList') conversationsList!: ElementRef;

  selectedConversationId: string | null = null;
  conversations: Conversation[] = [];
  isLoadingConversations: boolean = false;
  knowledgeUpdates: KnowledgeUpdate[] = [];
  isLoadingUpdates: boolean = false;

  constructor(
    private conversationService: ConversationService,
    private knowledgeUpdateService: KnowledgeUpdateService
  ) {}

  ngOnInit(): void {
    this.loadConversations();
    this.loadKnowledgeUpdates();
  }

  /**
   * Load conversations from service
   */
  private loadConversations(): void {
    this.isLoadingConversations = true;
    this.conversationService.getConversationList(10).subscribe({
      next: (response) => {
        this.conversations = response.conversations;
        this.isLoadingConversations = false;

        // Find an active conversation
        const activeConversation = this.conversations.find(conv => conv.status === 'active');

        if (activeConversation) {
          // If there's an active conversation, set it as selected and emit it
          this.selectedConversationId = activeConversation.id;
          this.selectConversation.emit(activeConversation);
        } else {
          // If no active conversation, go to welcome page
          this.selectedConversationId = null;
          this.goToWelcome.emit();
        }
      },
      error: (error) => {
        console.error('Error loading conversations:', error);
        this.isLoadingConversations = false;
        this.conversations = [];
        // On error, go to welcome page
        this.selectedConversationId = null;
        this.goToWelcome.emit();
      }
    });
  }

  /**
   * Load knowledge updates from service
   */
  private loadKnowledgeUpdates(): void {
    this.isLoadingUpdates = true;
    this.knowledgeUpdateService.getKnowledgeUpdatesList(5).subscribe({
      next: (response) => {
        this.knowledgeUpdates = response.updates;
        this.isLoadingUpdates = false;
      },
      error: (error) => {
        console.error('Error loading knowledge updates:', error);
        this.isLoadingUpdates = false;
        this.knowledgeUpdates = [];
      }
    });
  }

  startNewConversation() {
    this.startNewChat.emit();
  }

  onConversationClick(conversation: Conversation) {
    // Only set as active if not already active
      this.selectedConversationId = conversation.id;
      this.selectConversation.emit(conversation);
  }

  /**
   * Add a new conversation to the list and select it
   */
  addAndSelectConversation(conversation: Conversation): void {
    // Add the new conversation to the beginning of the list
    this.conversations.unshift(conversation);

    // Set it as selected
    this.selectedConversationId = conversation.id;

    // Emit the selection event
    this.selectConversation.emit(conversation);

    // Scroll to the top of the conversations list
    this.scrollToTop();
  }

  /**
   * Scroll the conversations list to the top
   */
  private scrollToTop(): void {
    try {
      if (this.conversationsList && this.conversationsList.nativeElement) {
        const element = this.conversationsList.nativeElement;
        // Use requestAnimationFrame for smoother scrolling
        requestAnimationFrame(() => {
          element.scrollTop = 0;
        });
      }
    } catch (err) {
      console.error('Error scrolling to top:', err);
    }
  }
}

