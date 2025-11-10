import { Component } from '@angular/core';

interface StatCard {
  id: string;
  icon: string;
  number: string | number;
  label: string;
  sublabel: string;
  color: string;
}

interface QuickAction {
  id: string;
  icon: string;
  title: string;
  description: string;
  color: string;
}

interface UnansweredQuestion {
  id: string;
  question: string;
  askedTime: string;
  views: number;
}

@Component({
  selector: 'app-sidebar-right',
  templateUrl: './sidebar-right.component.html',
  styleUrls: ['./sidebar-right.component.scss']
})
export class SidebarRightComponent {
  stats: StatCard[] = [
    {
      id: '1',
      icon: '📄',
      number: 4,
      label: 'Total document',
      sublabel: '3 Active | 1 Inactive',
      color: '#4a90e2'
    },
    {
      id: '2',
      icon: '🚩',
      number: 3,
      label: 'Flagged Answers',
      sublabel: 'Needs attention',
      color: '#ff6b9d'
    },
    {
      id: '3',
      icon: '⚠️',
      number: 1,
      label: 'Low Confidence',
      sublabel: 'Review recommended',
      color: '#f8b500'
    },
    {
      id: '4',
      icon: '💾',
      number: '1GB',
      label: 'Storage Used',
      sublabel: 'of 50 GB',
      color: '#7ed321'
    }
  ];

  quickActions: QuickAction[] = [
    {
      id: '1',
      icon: '⬆️',
      title: 'Upload Document',
      description: 'Add new document to KA',
      color: '#4a90e2'
    },
    {
      id: '2',
      icon: '🔍',
      title: 'Manage Filters',
      description: 'Assign filters and roles to document',
      color: '#f5a623'
    },
    {
      id: '3',
      icon: '📁',
      title: 'Manage Categories',
      description: 'Create, rename, or organize',
      color: '#9013fe'
    },
    {
      id: '4',
      icon: '🏷️',
      title: 'Assign to Categories',
      description: 'Add or remove docs. from categories',
      color: '#7ed321'
    },
    {
      id: '5',
      icon: '🔧',
      title: 'Troubleshooting Tool',
      description: 'Analyse coverage & document insights',
      color: '#f5a623'
    }
  ];

  unansweredQuestions: UnansweredQuestion[] = [
    {
      id: '1',
      question: 'Remote work equipment allowance?',
      askedTime: 'Asked 4 hours ago',
      views: 4
    },
    {
      id: '2',
      question: 'Holiday schedule for next quarter?',
      askedTime: 'Asked 4 hours ago',
      views: 1
    },
    {
      id: '3',
      question: 'Holiday schedule for next quarter?',
      askedTime: 'Asked 4 hours ago',
      views: 10
    }
  ];
}

