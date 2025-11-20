import { Injectable } from '@angular/core';

@Injectable({
  providedIn: 'root'
})
export class ApiConfigService {
  private apiBaseUrl: string;
  private wsBaseUrl: string;

  constructor() {
    this.apiBaseUrl = this.determineApiBaseUrl();
    this.wsBaseUrl = this.determineWsBaseUrl();
  }

  getApiBaseUrl(): string {
    return this.apiBaseUrl;
  }

  getWsBaseUrl(): string {
    return this.wsBaseUrl;
  }

  isInIframe(): boolean {
    return window !== window.parent;
  }

  private determineApiBaseUrl(): string {
    // Check if running in iframe
    const isInIframe = this.isInIframe();
    console.log('isInIframe:', isInIframe);
    
    if (isInIframe) {
      console.log('🖼️ Detected iframe environment - using absolute API URL');
      console.log('Base url:', `${window.location.origin}/api`);
      // Use absolute URL for iframe
      return `${window.location.origin}/api`;
    }
    
    console.log('🌐 Normal deployment - using relative API URL');
    // Normal deployment - use relative URL
    return '/api';
  }

  private determineWsBaseUrl(): string {
    const protocol = window.location.protocol === 'https:' ? 'wss' : 'ws';
    const isInIframe = this.isInIframe();
    
    if (isInIframe) {
      console.log('🖼️ WebSocket in iframe mode - using absolute URL');
      // Use absolute URL for iframe
      return `${protocol}://${window.location.host}`;
    }
    
    // Check if we're in development with ng serve
    if (window.location.port === '4200') {
      console.log('🔧 Development mode - WebSocket to localhost:8000');
      // Development with ng serve - point to FastAPI server
      return 'ws://localhost:8000';
    }
    
    console.log('🌐 Production mode - WebSocket to current host');
    // Production - use current host
    return `${protocol}://${window.location.host}`;
  }
}
