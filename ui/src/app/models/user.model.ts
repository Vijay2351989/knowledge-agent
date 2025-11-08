export interface User {
  id: number;
  name: string;
  email: string;
  age?: number;
  created_at?: string;
  updated_at?: string;
}

export interface UserCreate {
  name: string;
  email: string;
  age?: number;
}

export interface UserUpdate {
  name?: string;
  email?: string;
  age?: number;
}

