import { Injectable } from '@angular/core';
import { BehaviorSubject, Observable } from 'rxjs';

export interface LoginCredentials {
  userId: string;
  workspaceId: string;
  agentId: string;
  docsetName: string;
  role: 'Librarian' | 'User';
}

export interface AuthState {
  userId: string;
  workspaceId: string;
  agentId: string;
  docsetName: string;
  role: 'Librarian' | 'User';
  isLoggedIn: boolean;
  token?: string;
}

@Injectable({
  providedIn: 'root'
})
export class AuthService {
  private readonly STORAGE_KEY = 'auth_state';
  private authStateSubject = new BehaviorSubject<AuthState | null>(this.loadAuthState());
  public authState$ = this.authStateSubject.asObservable();

  constructor() {}

  /**
   * Login with user credentials
   */
  login(credentials: LoginCredentials): Observable<any> {
    // For now, we'll simulate a successful login
    // In a real application, this would call your backend API
    return new Observable(observer => {
      setTimeout(() => {
        const authState: AuthState = {
          userId: credentials.userId,
          workspaceId: credentials.workspaceId,
          agentId: credentials.agentId,
          docsetName: credentials.docsetName,
          role: credentials.role,
          isLoggedIn: true,
          token: this.generateMockToken()
        };

        this.saveAuthState(authState);
        this.authStateSubject.next(authState);
        observer.next(authState);
        observer.complete();
      }, 500);
    });
  }

  /**
   * Logout user
   */
  logout(): void {
    localStorage.removeItem(this.STORAGE_KEY);
    this.authStateSubject.next(null);
  }

  /**
   * Check if user is logged in
   */
  isLoggedIn(): boolean {
    const authState = this.authStateSubject.value;
    return authState !== null && authState.isLoggedIn;
  }

  /**
   * Get current auth state
   */
  getAuthState(): AuthState | null {
    return this.authStateSubject.value;
  }

  /**
   * Get user ID
   */
  getUserId(): string | null {
    return this.authStateSubject.value?.userId || null;
  }

  /**
   * Get workspace ID
   */
  getWorkspaceId(): string | null {
    return this.authStateSubject.value?.workspaceId || null;
  }

  /**
   * Get agent ID
   */
  getAgentId(): string | null {
    return this.authStateSubject.value?.agentId || null;
  }

  /**
   * Get docset name
   */
  getDocsetName(): string | null {
    return this.authStateSubject.value?.docsetName || null;
  }

  /**
   * Get user role
   */
  getRole(): 'Librarian' | 'User' | null {
    return this.authStateSubject.value?.role || null;
  }

  /**
   * Check if user is Librarian
   */
  isLibrarian(): boolean {
    return this.authStateSubject.value?.role === 'Librarian';
  }

  /**
   * Get auth token
   */
  getToken(): string | null {
    return this.authStateSubject.value?.token || null;
  }

  /**
   * Save auth state to localStorage
   */
  private saveAuthState(authState: AuthState): void {
    localStorage.setItem(this.STORAGE_KEY, JSON.stringify(authState));
  }

  /**
   * Load auth state from localStorage
   */
  private loadAuthState(): AuthState | null {
    try {
      const stored = localStorage.getItem(this.STORAGE_KEY);
      if (stored) {
        const authState = JSON.parse(stored) as AuthState;
        // Validate that the auth state is still valid
        if (authState.isLoggedIn && authState.userId && authState.workspaceId && authState.agentId) {
          return authState;
        }
      }
    } catch (error) {
      console.error('Error loading auth state:', error);
    }
    return null;
  }

  /**
   * Generate a mock token (in real app, this would come from backend)
   */
  private generateMockToken(): string {
    return 'mock_token_' + Date.now() + '_' + Math.random().toString(36).substring(2, 11);
  }
}

