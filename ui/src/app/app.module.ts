import { NgModule } from '@angular/core';
import { BrowserModule } from '@angular/platform-browser';
import { HttpClientModule, HTTP_INTERCEPTORS } from '@angular/common/http';
import { CommonModule } from '@angular/common';
import { ReactiveFormsModule, FormsModule } from '@angular/forms';

import { AppRoutingModule } from './app-routing.module';
import { AppComponent } from './app.component';
import { DashboardComponent } from './components/dashboard/dashboard.component';
import { SidebarLeftComponent } from './components/sidebar-left/sidebar-left.component';
import { MainContentComponent } from './components/main-content/main-content.component';
import { SidebarRightComponent } from './components/sidebar-right/sidebar-right.component';
import { ChatComponent } from './components/chat/chat.component';

import { WebsocketComponent } from './components/websocket/websocket.component';
import { ApiKeyInterceptor } from './interceptors/api-key.interceptor';
import { ApiConfigService } from './services/api-config.service';

@NgModule({
  declarations: [
    AppComponent,
    DashboardComponent,
    SidebarLeftComponent,
    MainContentComponent,
    SidebarRightComponent,
    ChatComponent,
    WebsocketComponent
  ],
  imports: [
    BrowserModule,
    AppRoutingModule,
    HttpClientModule,
    CommonModule,
    ReactiveFormsModule,
    FormsModule
  ],
  providers: [
    ApiConfigService,
    {
      provide: HTTP_INTERCEPTORS,
      useClass: ApiKeyInterceptor,
      multi: true
    }
  ],
  bootstrap: [AppComponent]
})
export class AppModule { }

