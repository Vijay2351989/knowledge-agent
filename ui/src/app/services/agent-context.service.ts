import { Injectable } from '@angular/core';
import { BehaviorSubject, Observable } from 'rxjs';

export interface AgentCredentials {
  userId: string;
  workspaceId: string;
  agentId: string;
  docsetId: string;
  role: 'Librarian' | 'User';
  invokerUrl: string;
  serviceApiKey: string;
}

export interface AgentContext {
  userId: string;
  workspaceId: string;
  agentId: string;
  docsetId: string;
  role: 'Librarian' | 'User';
  invokerUrl: string;
  serviceApiKey: string;
}

@Injectable({
  providedIn: 'root'
})
export class AgentContextService {
  private readonly STORAGE_KEY = 'agent_context';
  private contextSubject = new BehaviorSubject<AgentContext | null>(this.loadContext());
  public context$ = this.contextSubject.asObservable();

  constructor() {}

  /**
   * Set agent context
   */
  setContext(credentials: AgentCredentials) {
        const context: AgentContext = {
          userId: credentials.userId,
          workspaceId: credentials.workspaceId,
          agentId: credentials.agentId,
          docsetId: credentials.docsetId,
          role: credentials.role,
          invokerUrl: credentials.invokerUrl,
          serviceApiKey: credentials.serviceApiKey
        };
        this.saveContext(context);
        this.contextSubject.next(context);
  }

  /**
   * Clear context
   */
  clearContext(): void {
    localStorage.removeItem(this.STORAGE_KEY);
    this.contextSubject.next(null);
  }

  /**
   * Get current context
   */
  getContext(): AgentContext | null {
    return this.contextSubject.value;
  }

  /**
   * Get user ID
   */
  getUserId(): string | null {
    return this.contextSubject.value?.userId || null;
  }

  /**
   * Get workspace ID
   */
  getWorkspaceId(): string | null {
    return this.contextSubject.value?.workspaceId || null;
  }

  /**
   * Get agent ID
   */
  getAgentId(): string | null {
    return this.contextSubject.value?.agentId || null;
  }

  /**
   * Get docset ID
   */
  getDocsetId(): string | null {
    return this.contextSubject.value?.docsetId || null;
  }

  /**
   * Get user role
   */
  getRole(): 'Librarian' | 'User' | null {
    return this.contextSubject.value?.role || null;
  }

  /**
   * Check if user is Librarian
   */
  isLibrarian(): boolean {
    return this.contextSubject.value?.role === 'Librarian';
  }

  /**
   * Get invoker URL
   */
  getInvokerUrl(): string | null {
    return this.contextSubject.value?.invokerUrl || null;
  }

  /**
   * Get service API key
   */
  getServiceApiKey(): string | null {
    return this.contextSubject.value?.serviceApiKey || null;
  }

  /**
   * Save context to localStorage
   */
  private saveContext(context: AgentContext): void {
    localStorage.setItem(this.STORAGE_KEY, JSON.stringify(context));
  }

  /**
   * Load context from localStorage
   */
  private loadContext(): AgentContext | null {
    try {
      const stored = localStorage.getItem(this.STORAGE_KEY);
      if (stored) {
        const context = JSON.parse(stored) as AgentContext;
        if (context.userId && context.workspaceId && context.agentId) {
          return context;
        }
      }
    } catch (error) {
      console.error('Error loading agent context:', error);
    }
    return null;
  }
}