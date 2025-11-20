import { Component, OnInit } from '@angular/core';
import { AgentContextService } from './services/agent-context.service';

@Component({
  selector: 'app-root',
  templateUrl: './app.component.html',
  styleUrls: ['./app.component.scss']
})
export class AppComponent implements OnInit {
  title = 'Knowledge Agent UI';

  constructor(private agentContextService: AgentContextService) {}

  ngOnInit() {
    this.agentContextService.setContext({
      userId: 'user123',
      workspaceId: 'workspace123',
      agentId: 'agent123',
      docsetId: 'docset123',
      role: 'Librarian',
      invokerUrl: 'http://localhost:3000',
      serviceApiKey: 'test'
    });
  }
}

