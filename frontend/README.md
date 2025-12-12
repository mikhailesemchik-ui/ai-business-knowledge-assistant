# AI Business Knowledge Assistant - Frontend

A modern, responsive React application built with TypeScript, Tailwind CSS, and React Query for the AI Business Knowledge Assistant.

## Features

- **Modern Tech Stack**: React 18, TypeScript, Vite, Tailwind CSS
- **Component Library**: Fully typed, reusable UI components
- **Responsive Design**: Mobile-first approach with dark mode support
- **State Management**: React Query for server state, Context API for client state
- **Routing**: React Router v6 for navigation
- **Design System**: Custom design tokens matching the specification

## Project Structure

```
frontend/
├── src/
│   ├── components/
│   │   ├── ui/              # Core UI components
│   │   │   ├── Button.tsx
│   │   │   ├── Card.tsx
│   │   │   ├── Input.tsx
│   │   │   ├── Badge.tsx
│   │   │   └── index.ts
│   │   ├── layout/          # Layout components
│   │   │   ├── Sidebar.tsx
│   │   │   ├── MainLayout.tsx
│   │   │   └── index.ts
│   │   └── dashboard/       # Dashboard-specific components
│   │       ├── StatsCard.tsx
│   │       ├── QAHistoryCard.tsx
│   │       ├── UsageWidget.tsx
│   │       └── index.ts
│   ├── pages/               # Page components
│   │   └── Dashboard.tsx
│   ├── hooks/               # Custom React hooks
│   ├── api/                 # API client and endpoints
│   ├── types/               # TypeScript type definitions
│   ├── App.tsx              # Main app component with routing
│   ├── main.tsx             # Entry point
│   └── index.css            # Global styles and Tailwind
├── public/                  # Static assets
├── index.html               # HTML template
├── tailwind.config.js       # Tailwind configuration
├── postcss.config.js        # PostCSS configuration
├── tsconfig.json            # TypeScript configuration
├── vite.config.ts           # Vite configuration
└── package.json             # Dependencies and scripts
```

## Design System

### Colors

- **Primary**: `#f9f506` (Yellow brand color)
- **Background Light**: `#f8f8f5`
- **Background Dark**: `#23220f`
- **Surface Light**: `#ffffff`
- **Surface Dark**: `#2c2b18`
- **Text Main**: `#181811`
- **Text Secondary**: `#8c8b5f`

### Typography

- **Display Font**: Spline Sans
- **Body Font**: Noto Sans
- **Sizes**: xs (12px), sm (14px), base (16px), lg (18px), xl-4xl

### Border Radius

- Default: `1rem` (16px)
- Small: `0.5rem` (8px)
- Large: `1.5rem` (24px)
- XL: `2rem` (32px)
- Full: Pill shape

## Getting Started

### Prerequisites

- Node.js 18+ and npm

### Installation

```bash
# Navigate to frontend directory
cd frontend

# Install dependencies
npm install

# Start development server
npm run dev
```

The application will be available at `http://localhost:5173/`

### Build for Production

```bash
# Create production build
npm run build

# Preview production build
npm run preview
```

## Available Scripts

- `npm run dev` - Start development server
- `npm run build` - Build for production
- `npm run preview` - Preview production build
- `npm run lint` - Run ESLint

## Components

### UI Components

#### Button
```tsx
import { Button } from "@/components/ui";

<Button variant="primary" size="md" icon="add">
  Click Me
</Button>
```

Props:
- `variant`: "primary" | "secondary" | "ghost" | "danger"
- `size`: "sm" | "md" | "lg"
- `icon`: Material Symbols icon name
- `fullWidth`: boolean
- `loading`: boolean

#### Card
```tsx
import { Card } from "@/components/ui";

<Card variant="hover" padding="md">
  Card content
</Card>
```

Props:
- `variant`: "default" | "hover" | "clickable"
- `padding`: "none" | "sm" | "md" | "lg"

#### Input
```tsx
import { Input } from "@/components/ui";

<Input
  label="Email"
  type="email"
  icon="email"
  error="Invalid email"
/>
```

Props:
- `label`: string
- `error`: string
- `icon`: Material Symbols icon name
- `fullWidth`: boolean

#### Badge
```tsx
import { Badge } from "@/components/ui";

<Badge variant="success" size="md">
  Active
</Badge>
```

Props:
- `variant`: "default" | "success" | "warning" | "error" | "info"
- `size`: "sm" | "md"

### Layout Components

#### MainLayout
Wraps the entire application with sidebar and main content area.

```tsx
import { MainLayout } from "@/components/layout";

<MainLayout>
  <YourPageComponent />
</MainLayout>
```

#### Sidebar
Navigation sidebar with active route highlighting.

### Dashboard Components

#### StatsCard
Display key metrics with trend indicators.

#### QAHistoryCard
Show recent Q&A interactions with source references.

#### UsageWidget
Display usage metrics with progress bars.

## Pages

- **Dashboard** (`/`) - Overview with stats, recent Q&A, and usage metrics
- **Upload Documents** (`/upload`) - Coming soon
- **Knowledge Base** (`/knowledge`) - Coming soon
- **Q&A Chat** (`/chat`) - Coming soon
- **Settings** (`/settings`) - Coming soon

## Material Symbols Icons

The project uses Google's Material Symbols Outlined icon font. Use icons like this:

```tsx
<span className="material-symbols-outlined">icon_name</span>
```

Common icons:
- `dashboard`, `upload_file`, `library_books`, `chat_bubble`, `settings`
- `search`, `add`, `delete`, `edit`, `close`
- `arrow_forward`, `arrow_back`, `expand_more`, `check`

## Dark Mode

Dark mode is supported via Tailwind's `dark:` class modifier. Toggle by adding/removing the `dark` class on the `<html>` element.

```tsx
// Toggle dark mode
document.documentElement.classList.toggle('dark');
```

## Next Steps

1. **Implement remaining pages**:
   - Upload Documents page with drag-drop
   - Knowledge Base page with search and filtering
   - Q&A Chat interface with streaming responses
   - Settings page with preferences

2. **API Integration**:
   - Create API client in `src/api/`
   - Set up custom hooks in `src/hooks/`
   - Connect to backend FastAPI endpoints

3. **State Management**:
   - Add React Query hooks for data fetching
   - Implement form validation with React Hook Form + Zod

4. **Testing**:
   - Add Vitest for unit tests
   - Add React Testing Library for component tests
   - Add Playwright for E2E tests

5. **Performance**:
   - Implement code splitting
   - Add lazy loading for routes
   - Optimize images and assets

## Tech Stack

- **Framework**: React 18
- **Language**: TypeScript
- **Build Tool**: Vite
- **Styling**: Tailwind CSS
- **Routing**: React Router v6
- **State Management**: @tanstack/react-query (React Query)
- **Forms**: react-hook-form + zod
- **HTTP Client**: axios
- **Icons**: Material Symbols Outlined

## Browser Support

- Chrome (latest)
- Firefox (latest)
- Safari (latest)
- Edge (latest)

## License

See main project LICENSE file.
