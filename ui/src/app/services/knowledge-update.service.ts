import { Injectable } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { Observable, of } from 'rxjs';
import { delay } from 'rxjs/operators';
import { KnowledgeUpdate, KnowledgeUpdateListResponse } from '../models/knowledge-update.model';
import { AgentContextService } from './agent-context.service';

@Injectable({
  providedIn: 'root'
})
export class KnowledgeUpdateService {
  private readonly API_BASE_URL = '/api/knowledge-updates';

  constructor(
    private http: HttpClient,
    private agentContextService: AgentContextService
  ) {}

  /**
   * Get knowledge updates list
   * Currently returns dummy data of last 5 updates
   */
  getKnowledgeUpdatesList(limit: number = 5): Observable<KnowledgeUpdateListResponse> {
    // Get user info from agent context service
    const userId = this.agentContextService.getUserId();
    const workspaceId = this.agentContextService.getWorkspaceId();
    const agentId = this.agentContextService.getAgentId();
    const docsetId = this.agentContextService.getDocsetId();

    if (!userId || !workspaceId || !agentId || !docsetId) {
      return of({
        updates: [],
        total: 0,
        limit: limit
      });
    }

    // For now, return dummy data
    // In a real application, this would call:
    // this.http.get<KnowledgeUpdateListResponse>(
    //   `${this.API_BASE_URL}?userId=${userId}&workspaceId=${workspaceId}&agentId=${agentId}&docsetId=${docsetId}&limit=${limit}`
    // )
    return of(this.generateDummyUpdates(limit)).pipe(
      delay(500) // Simulate network delay
    );
  }

  /**
   * Get a specific knowledge update by ID
   */
  getKnowledgeUpdate(updateId: string): Observable<KnowledgeUpdate> {
    // For now, return dummy data
    // In a real application, this would call: this.http.get<KnowledgeUpdate>(`${this.API_BASE_URL}/${updateId}`)
    return of(this.generateDummyUpdate(updateId)).pipe(
      delay(300)
    );
  }

  /**
   * Create a new knowledge update
   */
  createKnowledgeUpdate(
    title: string,
    description: string,
    category?: string,
    tags?: string[]
  ): Observable<KnowledgeUpdate> {
    // For now, return dummy data
    // In a real application, this would call: this.http.post<KnowledgeUpdate>(this.API_BASE_URL, { title, description, category, tags })
    const newUpdate: KnowledgeUpdate = {
      id: 'update_' + Date.now(),
      title: title,
      description: description,
      status: 'new',
      date: 'Just now',
      timestamp: Date.now(),
      category: category,
      tags: tags
    };

    return of(newUpdate).pipe(
      delay(300)
    );
  }

  /**
   * Delete a knowledge update
   */
  deleteKnowledgeUpdate(updateId: string): Observable<{ success: boolean }> {
    // For now, return dummy data
    // In a real application, this would call: this.http.delete(`${this.API_BASE_URL}/${updateId}`)
    return of({ success: true }).pipe(
      delay(300)
    );
  }

  /**
   * Update a knowledge update
   */
  updateKnowledgeUpdate(
    updateId: string,
    title: string,
    description: string,
    category?: string,
    tags?: string[]
  ): Observable<KnowledgeUpdate> {
    // For now, return dummy data
    // In a real application, this would call: this.http.patch<KnowledgeUpdate>(`${this.API_BASE_URL}/${updateId}`, { title, description, category, tags })
    return of(this.generateDummyUpdate(updateId)).pipe(
      delay(300)
    );
  }

  /**
   * Generate dummy knowledge updates for testing
   */
  private generateDummyUpdates(count: number): KnowledgeUpdateListResponse {
    const updates: KnowledgeUpdate[] = [];
    const titles = [
      'New API Documentation Added',
      'Installation Guide Updated',
      'New Category: Cloud Services',
      'Security Best Practices Guide',
      'Database Configuration Tutorial'
    ];

    const descriptions = [
      'Comprehensive REST API documentation has been added to the knowledge base with examples and use cases',
      'Updated installation guide with new Windows 11 instructions and troubleshooting steps',
      'Added new category for cloud deployment documentation including AWS, Azure, and GCP',
      'New security best practices guide covering authentication, authorization, and data protection',
      'Detailed database configuration tutorial for MySQL, PostgreSQL, and MongoDB'
    ];

    const categories = [
      'API Documentation',
      'Installation',
      'Cloud Services',
      'Security',
      'Database'
    ];

    const tags = [
      ['api', 'rest', 'documentation'],
      ['installation', 'windows', 'setup'],
      ['cloud', 'deployment', 'aws'],
      ['security', 'authentication', 'best-practices'],
      ['database', 'configuration', 'tutorial']
    ];

    const now = Date.now();
    const dayInMs = 24 * 60 * 60 * 1000;

    for (let i = 0; i < Math.min(count, 5); i++) {
      const daysAgo = i;
      const timestamp = now - (daysAgo * dayInMs);
      const status: 'new' | 'updated' = i === 0 ? 'new' : 'updated';

      updates.push({
        id: `update_${i + 1}`,
        title: titles[i],
        description: descriptions[i],
        status: status,
        date: this.getTimeAgo(daysAgo),
        timestamp: timestamp,
        category: categories[i],
        tags: tags[i]
      });
    }

    // Sort by timestamp descending (newest first)
    updates.sort((a, b) => b.timestamp - a.timestamp);

    return {
      updates: updates,
      total: updates.length,
      limit: count
    };
  }

  /**
   * Generate a single dummy knowledge update
   */
  private generateDummyUpdate(updateId: string): KnowledgeUpdate {
    const titles = [
      'New API Documentation Added',
      'Installation Guide Updated',
      'New Category: Cloud Services',
      'Security Best Practices Guide',
      'Database Configuration Tutorial'
    ];

    const descriptions = [
      'Comprehensive REST API documentation has been added to the knowledge base',
      'Updated installation guide with new instructions',
      'Added new category for cloud deployment documentation',
      'New security best practices guide',
      'Detailed database configuration tutorial'
    ];

    const randomIndex = Math.floor(Math.random() * titles.length);
    const now = Date.now();

    return {
      id: updateId,
      title: titles[randomIndex],
      description: descriptions[randomIndex],
      status: 'updated',
      date: 'Today',
      timestamp: now,
      category: 'Documentation',
      tags: ['documentation', 'update']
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

