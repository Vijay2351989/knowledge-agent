import { Injectable } from '@angular/core';
import {
  HttpRequest,
  HttpHandler,
  HttpEvent,
  HttpInterceptor
} from '@angular/common/http';
import { Observable } from 'rxjs';

@Injectable()
export class ApiKeyInterceptor implements HttpInterceptor {
  private apiKey = 'sk_live_51234567890abcdefghijklmnopqrstuvwxyz';

  constructor() { }

  intercept(request: HttpRequest<unknown>, next: HttpHandler): Observable<HttpEvent<unknown>> {
    // Only add API key to /api requests
    if (request.url.includes('/api/')) {
      request = request.clone({
        setHeaders: {
          'X-API-Key': this.apiKey
        }
      });
    }

    return next.handle(request);
  }
}

