import { Component, OnInit } from '@angular/core';
import { Router } from '@angular/router';
import { AuthService } from '../../services/auth.service';

export interface LoginCredentials {
  userId: string;
  workspaceId: string;
  agentId: string;
  docsetName: string;
  role: 'Librarian' | 'User';
}

@Component({
  selector: 'app-login',
  templateUrl: './login.component.html',
  styleUrls: ['./login.component.scss']
})
export class LoginComponent implements OnInit {
  userId: string = '';
  workspaceId: string = '';
  agentId: string = '';
  docsetName: string = '';
  role: 'Librarian' | 'User' = 'User';
  isLoading: boolean = false;
  errorMessage: string = '';

  roles = ['Librarian', 'User'];

  constructor(
    private authService: AuthService,
    private router: Router
  ) {}

  ngOnInit(): void {
    // Check if user is already logged in
    if (this.authService.isLoggedIn()) {
      this.router.navigate(['/dashboard']);
    }
  }

  onLogin(): void {
    // Validate inputs
    if (!this.userId.trim() || !this.workspaceId.trim() || !this.agentId.trim() || !this.docsetName.trim()) {
      this.errorMessage = 'Please fill in all fields';
      return;
    }

    this.isLoading = true;
    this.errorMessage = '';

    const credentials: LoginCredentials = {
      userId: this.userId.trim(),
      workspaceId: this.workspaceId.trim(),
      agentId: this.agentId.trim(),
      docsetName: this.docsetName.trim(),
      role: this.role
    };

    // Call auth service to login
    this.authService.login(credentials).subscribe(
      (response) => {
        this.isLoading = false;
        // Navigate to dashboard on successful login
        this.router.navigate(['/dashboard']);
      },
      (error) => {
        this.isLoading = false;
        this.errorMessage = error.error?.message || 'Login failed. Please try again.';
      }
    );
  }

  onClearFields(): void {
    this.userId = '';
    this.workspaceId = '';
    this.agentId = '';
    this.docsetName = '';
    this.role = 'User';
    this.errorMessage = '';
  }
}

