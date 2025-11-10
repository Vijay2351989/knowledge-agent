import { Component, Input, Output, EventEmitter, ViewChild, ElementRef, AfterViewChecked, SimpleChanges, OnChanges, AfterViewInit } from '@angular/core';

export interface ChatMessage {
  id: string;
  type: 'user' | 'bot';
  content: string;
  timestamp: string;
}

export interface ChatResponse {
  id: string;
  confidence: string;
  content: string;
  timestamp: string;
}

export interface MessagePair {
  userMessage: ChatMessage;
  botResponse: ChatResponse;
}

@Component({
  selector: 'app-chat',
  templateUrl: './chat.component.html',
  styleUrls: ['./chat.component.scss']
})
export class ChatComponent implements AfterViewChecked, OnChanges, AfterViewInit {
  @Input() chatTitle: string = '';
  @Input() messageCount: number = 0;
  @Input() messagePairs: MessagePair[] = [];
  @Input() currentUserMessage: ChatMessage | null = null;
  @Output() sendMessage = new EventEmitter<string>();
  @Output() backToWelcome = new EventEmitter<void>();

  @ViewChild('messagesContainer') messagesContainer!: ElementRef;

  newChatQuestion = '';
  private shouldScroll = true;

  ngAfterViewInit() {
    // Scroll to bottom on initial load with delay to ensure DOM is ready
    setTimeout(() => {
      this.scrollToBottom();
    }, 100);
  }

  ngOnChanges(changes: SimpleChanges) {
    if (changes['messagePairs'] || changes['currentUserMessage']) {
      this.shouldScroll = true;
    }
  }

  ngAfterViewChecked() {
    if (this.shouldScroll) {
      this.scrollToBottom();
      this.shouldScroll = false;
    }
  }

  private scrollToBottom(): void {
    try {
      if (this.messagesContainer && this.messagesContainer.nativeElement) {
        const element = this.messagesContainer.nativeElement;
        // Use requestAnimationFrame for smoother scrolling
        requestAnimationFrame(() => {
          element.scrollTop = element.scrollHeight;
        });
      }
    } catch (err) {
      console.error('Error scrolling to bottom:', err);
    }
  }

  sendChatMessage() {
    if (this.newChatQuestion.trim()) {
      this.shouldScroll = true;
      this.sendMessage.emit(this.newChatQuestion);
      this.newChatQuestion = '';
    }
  }

  onBackClick() {
    this.backToWelcome.emit();
  }
}

