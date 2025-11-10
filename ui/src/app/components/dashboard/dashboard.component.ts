import { Component, ViewChild } from '@angular/core';
import { MainContentComponent } from '../main-content/main-content.component';
import { SidebarLeftComponent } from '../sidebar-left/sidebar-left.component';
import { AuthService } from '../../services/auth.service';

@Component({
  selector: 'app-dashboard',
  templateUrl: './dashboard.component.html',
  styleUrls: ['./dashboard.component.scss']
})
export class DashboardComponent {
  @ViewChild(MainContentComponent) mainContent!: MainContentComponent;
  @ViewChild(SidebarLeftComponent) sidebarLeft!: SidebarLeftComponent;

  activeTab = 'home';
  isLibrarian: boolean = false;

  tabs = [
    { id: 'home', label: 'Home' },
    { id: 'documents', label: 'Documents' },
    { id: 'analyzer', label: 'Question Analyser' },
    { id: 'answers', label: 'Answer Management' },
    { id: 'settings', label: 'Settings' }
  ];

  constructor(private authService: AuthService) {
    this.isLibrarian = this.authService.isLibrarian();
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
}

