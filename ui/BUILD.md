# Building the Angular UI

## Prerequisites

- Node.js 18+ and npm 9+
- Angular CLI 17+

## Installation

```bash
cd ui
npm install
```

## Development Server

```bash
npm start
```

Navigate to `http://localhost:4200/`. The application will automatically reload if you change any of the source files.

## Build for Production

```bash
npm run build
```

The build artifacts will be stored in the `dist/knowledge-agent-ui/` directory.

## Project Structure

```
ui/
├── src/
│   ├── app/
│   │   ├── components/
│   │   │   ├── user-list/          # List all users
│   │   │   └── user-form/          # Create/Edit user form
│   │   ├── models/
│   │   │   └── user.model.ts       # User interface definitions
│   │   ├── services/
│   │   │   └── user.service.ts     # API communication service
│   │   ├── app.component.ts        # Root component
│   │   └── app.routes.ts           # Route definitions
│   ├── index.html                  # Main HTML file
│   ├── main.ts                     # Application entry point
│   └── styles.scss                 # Global styles
├── angular.json                    # Angular CLI configuration
├── tsconfig.json                   # TypeScript configuration
└── package.json                    # Dependencies
```

## Features

- ✅ View all users in a table
- ✅ Create new users
- ✅ Edit existing users
- ✅ Delete users
- ✅ Form validation
- ✅ Error handling
- ✅ Loading states
- ✅ Responsive design with Bootstrap 5

## API Integration

The UI communicates with the backend API at `/api/users` endpoint:

- `GET /api/users` - Get all users
- `GET /api/users/:id` - Get user by ID
- `POST /api/users` - Create new user
- `PUT /api/users/:id` - Update user
- `DELETE /api/users/:id` - Delete user

## Building and Serving from Backend

After building the Angular app:

1. Build the Angular app: `npm run build`
2. The backend will serve the built files from `ui/dist/knowledge-agent-ui/`
3. Access the UI at `http://localhost:8000/`

