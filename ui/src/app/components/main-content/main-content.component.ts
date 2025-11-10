import { Component, OnInit, Output, EventEmitter } from '@angular/core';
import { ConversationMessagesService } from '../../services/conversation-messages.service';
import { ConversationService } from '../../services/conversation.service';
import { MessagePair, ChatMessage, ChatResponse } from '../../models/message.model';

interface PopularQuestion {
  id: string;
  question: string;
}

@Component({
  selector: 'app-main-content',
  templateUrl: './main-content.component.html',
  styleUrls: ['./main-content.component.scss']
})
export class MainContentComponent implements OnInit {
  @Output() conversationCreated = new EventEmitter<any>();

  messageCount = 0;
  userQuestion = '';
  currentView: 'welcome' | 'chat' = 'welcome';
  chatTitle = '';
  messagePairs: MessagePair[] = [];
  currentUserMessage: ChatMessage | null = null;
  activeConversationId: string | null = null;
  isLoadingMessages: boolean = false;

  constructor(
    private conversationMessagesService: ConversationMessagesService,
    private conversationService: ConversationService
  ) {}

  popularQuestions: PopularQuestion[] = [
    { id: '1', question: 'How do I reset my password?' },
    { id: '2', question: 'Where can I find the employee handbook?' },
    { id: '3', question: 'What is our remote work policy?' },
    { id: '4', question: 'How to request time off?' }
  ];

  ngOnInit(): void {
    // Component initialization if needed
  }

  sendMessage() {
    if (this.userQuestion.trim()) {
      this.chatTitle = this.userQuestion;
      this.startChat(this.userQuestion);
      this.userQuestion = '';
    }
  }

  selectQuestion(question: string) {
    this.userQuestion = question;
  }

  startChat(question: string) {
    this.currentView = 'chat';
    this.messagePairs = [];
    this.currentUserMessage = null;
    this.messageCount = 0;

    // Only add user message if question is not empty
    if (question.trim()) {
      // Step 1: Create a new conversation with the question as title
      this.conversationService.createConversation(question, question).subscribe({
        next: (conversation) => {
          // Step 2: Set the conversation as active
          this.activeConversationId = conversation.id;
          this.chatTitle = conversation.title;

          // Step 3: Create user message
          const userMsg: ChatMessage = {
            id: String(this.messagePairs.length + 1),
            type: 'user',
            content: question,
            timestamp: this.getCurrentTime()
          };
          this.currentUserMessage = userMsg;
          this.messageCount = 1;

          // Step 4: Send message on the new conversation
          this.conversationMessagesService.sendMessage(question, this.activeConversationId).subscribe({
            next: (botResponse: ChatResponse) => {
              // Create message pair
              if (this.currentUserMessage) {
                this.messagePairs.push({
                  userMessage: this.currentUserMessage,
                  botResponse: botResponse
                });
                this.currentUserMessage = null;
              }
              this.messageCount = this.messagePairs.length * 2;

              // Step 5: Emit event to add conversation to sidebar only after message is sent
              this.conversationCreated.emit(conversation);
            },
            error: (error) => {
              console.error('Error sending message:', error);
              // Create error response
              const errorResponse: ChatResponse = {
                id: String(this.messagePairs.length + 2),
                confidence: 'Error',
                content: 'Sorry, there was an error processing your request. Please try again.',
                timestamp: this.getCurrentTime()
              };

              if (this.currentUserMessage) {
                this.messagePairs.push({
                  userMessage: this.currentUserMessage,
                  botResponse: errorResponse
                });
                this.currentUserMessage = null;
              }
              this.messageCount = this.messagePairs.length * 2;
            }
          });
        },
        error: (error) => {
          console.error('Error creating conversation:', error);
          // Show error message to user
          const errorResponse: ChatResponse = {
            id: '1',
            confidence: 'Error',
            content: 'Sorry, there was an error creating a new conversation. Please try again.',
            timestamp: this.getCurrentTime()
          };

          const userMsg: ChatMessage = {
            id: '0',
            type: 'user',
            content: question,
            timestamp: this.getCurrentTime()
          };

          this.messagePairs.push({
            userMessage: userMsg,
            botResponse: errorResponse
          });
          this.messageCount = 2;
        }
      });
    }
  }

  onChatSendMessage(question: string) {
    const userMsg: ChatMessage = {
      id: String(this.messagePairs.length * 2 + 1),
      type: 'user',
      content: question,
      timestamp: this.getCurrentTime()
    };
    this.currentUserMessage = userMsg;
    this.messageCount = this.messagePairs.length * 2 + 1;

    // Call service to get bot response (pass conversationId if available)
    this.conversationMessagesService.sendMessage(question, this.activeConversationId || undefined).subscribe({
      next: (botResponse: ChatResponse) => {
        // Create message pair
        if (this.currentUserMessage) {
          this.messagePairs.push({
            userMessage: this.currentUserMessage,
            botResponse: botResponse
          });
          this.currentUserMessage = null;
        }
        this.messageCount = this.messagePairs.length * 2;
      },
      error: (error) => {
        console.error('Error sending message:', error);
        // Create error response
        const errorResponse: ChatResponse = {
          id: String(this.messagePairs.length * 2 + 2),
          confidence: 'Error',
          content: 'Sorry, there was an error processing your request. Please try again.',
          timestamp: this.getCurrentTime()
        };

        if (this.currentUserMessage) {
          this.messagePairs.push({
            userMessage: this.currentUserMessage,
            botResponse: errorResponse
          });
          this.currentUserMessage = null;
        }
        this.messageCount = this.messagePairs.length * 2;
      }
    });
  }

  backToWelcome() {
    this.currentView = 'welcome';
    this.messagePairs = [];
    this.currentUserMessage = null;
    this.messageCount = 0;
  }

  startNewChatView() {
    this.currentView = 'welcome';
    this.chatTitle = '';
    this.messagePairs = [];
    this.currentUserMessage = null;
    this.messageCount = 0;
    this.userQuestion = '';
  }

  openConversation(conversation: any) {
    this.chatTitle = conversation.title;
    this.activeConversationId = conversation.id;
    this.currentView = 'chat';
    this.currentUserMessage = null;
    this.isLoadingMessages = true;

    // Load message pairs from service
    this.conversationMessagesService.getConversationMessages(conversation.id, 10).subscribe({
      next: (response) => {
        this.messagePairs = response.messagePairs;
        this.messageCount = this.messagePairs.length * 2;
        this.isLoadingMessages = false;
      },
      error: (error) => {
        console.error('Error loading conversation messages:', error);
        this.messagePairs = [];
        this.messageCount = 0;
        this.isLoadingMessages = false;
      }
    });
  }

  private getCurrentTime(): string {
    const now = new Date();
    return now.toLocaleTimeString('en-US', { hour: '2-digit', minute: '2-digit', hour12: false });
  }
}

