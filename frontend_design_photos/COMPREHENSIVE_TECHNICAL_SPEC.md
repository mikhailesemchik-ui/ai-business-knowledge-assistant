# AI Business Knowledge Assistant - Comprehensive Frontend Technical Specification

**Version:** 1.0
**Last Updated:** December 2024
**Tech Stack:** React + TypeScript + Tailwind CSS + React Query
**Based on:** HTML prototypes + Design screenshots analysis

---

## Table of Contents

1. [Design System Foundation](#1-design-system-foundation)
2. [Layout System](#2-layout-system)
3. [Component Library](#3-component-library)
4. [Page Specifications](#4-page-specifications)
5. [API Integration](#5-api-integration)
6. [State Management](#6-state-management)
7. [Accessibility](#7-accessibility)
8. [Performance](#8-performance)
9. [Testing Strategy](#9-testing-strategy)

---

## 1. Design System Foundation

### 1.1 Typography

```typescript
// Font Families
const fonts = {
  display: ['Spline Sans', 'sans-serif'],
  body: ['Noto Sans', 'sans-serif'],
};

// Font Weights
const fontWeights = {
  light: 300,
  regular: 400,
  medium: 500,
  semibold: 600,
  bold: 700,
};

// Font Sizes
const fontSizes = {
  xs: '0.75rem',    // 12px
  sm: '0.875rem',   // 14px
  base: '1rem',     // 16px
  lg: '1.125rem',   // 18px
  xl: '1.25rem',    // 20px
  '2xl': '1.5rem',  // 24px
  '3xl': '1.875rem', // 30px
  '4xl': '2.25rem', // 36px
};
```

**Tailwind Config:**
```javascript
fontFamily: {
  display: ['Spline Sans', 'sans-serif'],
  body: ['Noto Sans', 'sans-serif'],
}
```

### 1.2 Color Palette

```typescript
interface ColorTokens {
  // Brand
  primary: '#f9f506';           // Yellow brand color
  'primary-hover': '#e6e205';   // Darker yellow on hover

  // Backgrounds
  'background-light': '#f8f8f5';
  'background-dark': '#23220f';

  // Surfaces (cards, panels)
  'surface-light': '#ffffff';
  'surface-dark': '#2c2b18';     // or #2d2c1b

  // Text
  'text-main': '#181811';
  'text-secondary': '#8c8b5f';

  // Borders
  'border-light': '#e6e6db';     // or #e5e5e0
  'border-dark': '#3a392a';      // or #3a3a2a

  // Status Colors
  success: '#078816';
  'success-bg': '#e6f6e8';
  warning: '#f9f506';
  'warning-bg': 'rgba(249, 245, 6, 0.2)';
  error: '#d93025';
  'error-bg': '#ffeeee';
}
```

**Tailwind Config:**
```javascript
theme: {
  extend: {
    colors: {
      primary: '#f9f506',
      'primary-hover': '#e6e205',
      'background-light': '#f8f8f5',
      'background-dark': '#23220f',
      'surface-light': '#ffffff',
      'surface-dark': '#2c2b18',
      'text-main': '#181811',
      'text-secondary': '#8c8b5f',
    }
  }
}
```

### 1.3 Spacing Scale

**System:** Based on 4px (0.25rem) increments

```typescript
const spacing = {
  0: '0',
  1: '0.25rem',   // 4px
  2: '0.5rem',    // 8px
  3: '0.75rem',   // 12px
  4: '1rem',      // 16px
  5: '1.25rem',   // 20px
  6: '1.5rem',    // 24px
  8: '2rem',      // 32px
  10: '2.5rem',   // 40px
  12: '3rem',     // 48px
  16: '4rem',     // 64px
};
```

**Common Usage:**
- Card padding: `p-5` or `p-6` (20px or 24px)
- Section gaps: `gap-4`, `gap-6`, `gap-8`
- Page padding: `px-6 py-8` mobile, `px-12 py-10` desktop

### 1.4 Border Radius

```typescript
const borderRadius = {
  sm: '0.5rem',     // 8px
  DEFAULT: '1rem',  // 16px
  lg: '1.5rem',     // 24px
  xl: '2rem',       // 32px
  '2xl': '3rem',    // 48px
  full: '9999px',   // Pill shape
};
```

**Usage Guidelines:**
- Buttons/Pills: `rounded-full`
- Cards: `rounded-xl` or `rounded-2xl`
- Inputs: `rounded-full` or `rounded-lg`
- Avatars: `rounded-full`
- Modals: `rounded-2xl`

### 1.5 Shadows

```css
/* Tailwind shadow utilities */
.shadow-sm {
  box-shadow: 0 1px 2px 0 rgb(0 0 0 / 0.05);
}

.shadow {
  box-shadow: 0 1px 3px 0 rgb(0 0 0 / 0.1), 0 1px 2px -1px rgb(0 0 0 / 0.1);
}

.shadow-md {
  box-shadow: 0 4px 6px -1px rgb(0 0 0 / 0.1), 0 2px 4px -2px rgb(0 0 0 / 0.1);
}

.shadow-lg {
  box-shadow: 0 10px 15px -3px rgb(0 0 0 / 0.1), 0 4px 6px -4px rgb(0 0 0 / 0.1);
}
```

**Usage:**
- Cards at rest: `shadow-sm`
- Cards on hover: `shadow-md`
- Modals/Dropdowns: `shadow-lg`
- Floating buttons: `shadow-lg`

### 1.6 Transitions

```typescript
const transitions = {
  colors: 'transition-colors duration-200 ease',
  all: 'transition-all duration-300 ease',
  transform: 'transition-transform duration-200 ease',
  shadow: 'transition-shadow duration-200 ease',
};
```

**Standard animation timing:** 200-300ms

---

## 2. Layout System

### 2.1 Application Shell

```typescript
interface AppLayoutProps {
  children: React.ReactNode;
  showSidebar?: boolean;
}

const AppLayout: React.FC<AppLayoutProps> = ({ children, showSidebar = true }) => (
  <div className="flex h-screen w-full overflow-hidden">
    {showSidebar && <Sidebar />}
    <main className="flex-1 overflow-y-auto">
      {children}
    </main>
  </div>
);
```

### 2.2 Sidebar Specifications

**Dimensions:**
- Width: `280px` (w-72 in Tailwind)
- Height: `100vh` (full screen)
- Position: Fixed
- Z-index: 20

**Structure:**
```tsx
<aside className="w-72 h-full flex flex-col bg-surface-light dark:bg-surface-dark border-r border-border-light dark:border-border-dark">
  {/* Logo Section */}
  <div className="p-6 pb-2">
    <Logo />
    <Navigation />
  </div>

  {/* Bottom User Section */}
  <div className="mt-auto p-6 border-t border-border-light dark:border-border-dark">
    <UserProfile />
  </div>
</aside>
```

**Navigation Item States:**
```tsx
// Default (inactive)
className="flex items-center gap-3 px-4 py-3 rounded-full hover:bg-gray-100 dark:hover:bg-gray-800 transition-colors"

// Active
className="flex items-center gap-3 px-4 py-3 rounded-full bg-primary text-black shadow-sm"
```

### 2.3 Main Content Area

**Max Width:** 1200px - 1280px
**Padding:**
- Mobile: `px-6 py-8`
- Desktop: `px-12 py-10`

```tsx
<main className="flex-1 overflow-y-auto bg-background-light dark:bg-background-dark">
  <div className="max-w-[1280px] mx-auto px-6 py-8 md:px-12 md:py-10">
    {children}
  </div>
</main>
```

### 2.4 Responsive Breakpoints

```typescript
const breakpoints = {
  sm: '640px',   // Small devices
  md: '768px',   // Tablets
  lg: '1024px',  // Desktops
  xl: '1280px',  // Large desktops
  '2xl': '1536px', // Extra large
};
```

**Responsive Patterns:**

```tsx
// Sidebar visibility
<aside className="hidden md:flex w-72 ...">

// Grid columns
<div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-4">

// Text sizes
<h1 className="text-2xl md:text-3xl lg:text-4xl">
```

---

## 3. Component Library

### 3.1 Button Component

```tsx
interface ButtonProps {
  variant?: 'primary' | 'secondary' | 'ghost' | 'danger';
  size?: 'sm' | 'md' | 'lg';
  icon?: React.ReactNode;
  children: React.ReactNode;
  onClick?: () => void;
  disabled?: boolean;
  fullWidth?: boolean;
}

const Button: React.FC<ButtonProps> = ({
  variant = 'primary',
  size = 'md',
  icon,
  children,
  ...props
}) => {
  const baseClasses = 'inline-flex items-center justify-center gap-2 rounded-full font-bold transition-all';

  const variantClasses = {
    primary: 'bg-primary hover:bg-primary-hover text-black shadow-sm',
    secondary: 'bg-surface-light dark:bg-surface-dark border border-border-light hover:bg-gray-50',
    ghost: 'hover:bg-gray-100 dark:hover:bg-gray-800',
    danger: 'bg-red-500 hover:bg-red-600 text-white',
  };

  const sizeClasses = {
    sm: 'h-8 px-4 text-xs',
    md: 'h-10 px-6 text-sm',
    lg: 'h-12 px-8 text-base',
  };

  return (
    <button
      className={`${baseClasses} ${variantClasses[variant]} ${sizeClasses[size]}`}
      {...props}
    >
      {icon}
      {children}
    </button>
  );
};
```

**Usage Examples:**
```tsx
<Button variant="primary" icon={<Icon name="upload" />}>
  Upload Files
</Button>

<Button variant="ghost" size="sm">
  Cancel
</Button>
```

### 3.2 Card Component

```tsx
interface CardProps {
  children: React.ReactNode;
  hover?: boolean;
  onClick?: () => void;
  className?: string;
}

const Card: React.FC<CardProps> = ({ children, hover = false, onClick, className = '' }) => {
  const hoverClass = hover
    ? 'hover:border-primary/50 hover:shadow-md cursor-pointer'
    : '';

  return (
    <div
      className={`
        bg-surface-light dark:bg-surface-dark
        rounded-2xl border border-border-light dark:border-border-dark
        shadow-sm transition-all
        ${hoverClass}
        ${className}
      `}
      onClick={onClick}
    >
      {children}
    </div>
  );
};
```

### 3.3 Input Component

```tsx
interface InputProps extends React.InputHTMLAttributes<HTMLInputElement> {
  label?: string;
  error?: string;
  icon?: React.ReactNode;
  fullWidth?: boolean;
}

const Input: React.FC<InputProps> = ({
  label,
  error,
  icon,
  fullWidth = false,
  ...props
}) => {
  return (
    <div className={fullWidth ? 'w-full' : ''}>
      {label && (
        <label className="block text-sm font-medium text-text-main dark:text-white mb-2">
          {label}
        </label>
      )}
      <div className="relative">
        {icon && (
          <div className="absolute inset-y-0 left-0 pl-4 flex items-center pointer-events-none">
            {icon}
          </div>
        )}
        <input
          className={`
            block w-full rounded-full border-2
            ${icon ? 'pl-12' : 'pl-6'} pr-6 py-3
            border-border-light dark:border-border-dark
            bg-surface-light dark:bg-surface-dark
            text-text-main dark:text-white
            placeholder:text-text-secondary
            focus:border-primary focus:ring-0
            transition-colors shadow-sm
            ${error ? 'border-red-500' : ''}
          `}
          {...props}
        />
      </div>
      {error && (
        <p className="mt-2 text-sm text-red-600">{error}</p>
      )}
    </div>
  );
};
```

### 3.4 Badge Component

```tsx
interface BadgeProps {
  children: React.ReactNode;
  variant: 'success' | 'warning' | 'error' | 'info';
  size?: 'sm' | 'md';
  dot?: boolean;
}

const Badge: React.FC<BadgeProps> = ({ children, variant, size = 'md', dot = false }) => {
  const variantClasses = {
    success: 'bg-success-bg text-success border-green-200 dark:bg-green-900/40 dark:text-green-400',
    warning: 'bg-warning-bg text-yellow-800 dark:text-yellow-200 border-primary/40',
    error: 'bg-error-bg text-error border-red-200 dark:bg-red-900/30 dark:text-red-400',
    info: 'bg-gray-100 text-gray-700 border-gray-200 dark:bg-gray-800 dark:text-gray-300',
  };

  const sizeClasses = {
    sm: 'px-2 py-0.5 text-xs',
    md: 'px-2.5 py-1 text-xs',
  };

  return (
    <span className={`
      inline-flex items-center rounded-full font-medium border
      ${variantClasses[variant]} ${sizeClasses[size]}
    `}>
      {dot && (
        <span className="w-1.5 h-1.5 rounded-full bg-current mr-1.5" />
      )}
      {children}
    </span>
  );
};
```

**Usage:**
```tsx
<Badge variant="success" dot>Indexed</Badge>
<Badge variant="warning">Processing</Badge>
<Badge variant="error">Error</Badge>
```

### 3.5 Stats Card Component

```tsx
interface StatsCardProps {
  icon: React.ReactNode;
  label: string;
  value: string | number;
  change?: {
    value: string;
    trend: 'up' | 'down';
  };
  badge?: React.ReactNode;
}

const StatsCard: React.FC<StatsCardProps> = ({ icon, label, value, change, badge }) => {
  return (
    <Card className="p-6 flex flex-col gap-4">
      <div className="flex justify-between items-start">
        <div className="p-2 bg-primary/20 rounded-full text-black dark:text-yellow-200">
          {icon}
        </div>
        {change && (
          <span className={`
            px-2 py-1 rounded-full text-xs font-bold
            ${change.trend === 'up' ? 'text-success bg-success-bg' : 'text-red-600 bg-red-50'}
          `}>
            {change.value}
          </span>
        )}
        {badge}
      </div>
      <div>
        <p className="text-text-secondary dark:text-gray-400 text-sm font-medium">{label}</p>
        <p className="text-text-main dark:text-white text-3xl font-bold mt-1">{value}</p>
      </div>
    </Card>
  );
};
```

### 3.6 Table Component

```tsx
interface Column<T> {
  header: string;
  accessor: keyof T | ((row: T) => React.ReactNode);
  align?: 'left' | 'center' | 'right';
}

interface TableProps<T> {
  data: T[];
  columns: Column<T>[];
  onRowClick?: (row: T) => void;
}

function Table<T>({ data, columns, onRowClick }: TableProps<T>) {
  return (
    <div className="rounded-2xl border border-border-light dark:border-border-dark bg-surface-light dark:bg-surface-dark overflow-hidden shadow-sm">
      <div className="overflow-x-auto">
        <table className="w-full text-left border-collapse">
          <thead>
            <tr className="border-b border-border-light dark:border-border-dark bg-gray-50 dark:bg-gray-900">
              {columns.map((col, idx) => (
                <th
                  key={idx}
                  className={`
                    px-6 py-4 text-xs font-semibold text-text-secondary dark:text-gray-400
                    uppercase tracking-wider text-${col.align || 'left'}
                  `}
                >
                  {col.header}
                </th>
              ))}
            </tr>
          </thead>
          <tbody className="divide-y divide-border-light dark:divide-border-dark">
            {data.map((row, rowIdx) => (
              <tr
                key={rowIdx}
                className="hover:bg-gray-50 dark:hover:bg-gray-900 transition-colors"
                onClick={() => onRowClick?.(row)}
              >
                {columns.map((col, colIdx) => (
                  <td key={colIdx} className="px-6 py-4 whitespace-nowrap">
                    {typeof col.accessor === 'function'
                      ? col.accessor(row)
                      : String(row[col.accessor])}
                  </td>
                ))}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
```

---

## 4. Page Specifications

### 4.1 Dashboard Page

**Route:** `/dashboard` or `/`

**Layout:**
- Sidebar (left, 280px)
- Main content (flex-1, max-width 1280px)

**Components:**

#### 4.1.1 Header Section
```tsx
<div className="flex flex-col md:flex-row justify-between items-start md:items-end gap-6">
  <div className="flex flex-col gap-2">
    <h1 className="text-4xl font-black tracking-tight">
      Welcome back, {userName}
    </h1>
    <p className="text-lg text-text-secondary">
      Ready to gain insights from your knowledge base?
    </p>
  </div>

  {/* Search Widget */}
  <div className="w-full md:w-[480px]">
    <SearchBar placeholder="Ask anything about your documents…" />
  </div>
</div>
```

#### 4.1.2 Stats Grid
```tsx
<div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
  <StatsCard
    icon={<MaterialIcon name="article" />}
    label="Documents Indexed"
    value="1,248"
    change={{ value: '+12%', trend: 'up' }}
  />
  <StatsCard
    icon={<MaterialIcon name="memory" />}
    label="Chunks Processed"
    value="45,032"
    change={{ value: '+5%', trend: 'up' }}
  />
  <StatsCard
    icon={<MaterialIcon name="update" />}
    label="Last Update"
    value="12m ago"
  />
  <StatsCard
    icon={<MaterialIcon name="check_circle" />}
    label="System Status"
    value="Operational"
    badge={<StatusIndicator status="online" />}
  />
</div>
```

#### 4.1.3 Main Content Split
```tsx
<div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
  {/* Recent Q&A History (2/3 width) */}
  <div className="lg:col-span-2">
    <QAHistoryList items={recentQA} />
  </div>

  {/* Sidebar Widgets (1/3 width) */}
  <div className="flex flex-col gap-6">
    <QuickUploadWidget />
    <UsageStatsWidget />
  </div>
</div>
```

#### 4.1.4 Q&A History Card
```tsx
interface QAHistoryItem {
  id: string;
  question: string;
  answer: string;
  timestamp: string;
  source: {
    filename: string;
    icon: string;
  };
}

const QAHistoryCard: React.FC<{ item: QAHistoryItem }> = ({ item }) => (
  <Card hover className="p-5 cursor-pointer">
    <div className="flex justify-between items-start mb-2">
      <h3 className="text-lg font-semibold">{item.question}</h3>
      <span className="text-xs font-medium text-text-secondary bg-gray-100 px-2 py-1 rounded-full">
        {item.timestamp}
      </span>
    </div>
    <p className="text-sm text-text-secondary line-clamp-2 mb-3">
      {item.answer}
    </p>
    <div className="flex items-center gap-2">
      <MaterialIcon name="description" className="text-primary text-sm" />
      <span className="text-xs font-medium text-text-secondary">
        Source: {item.source.filename}
      </span>
    </div>
  </Card>
);
```

### 4.2 Upload Documents Page

**Route:** `/upload`

#### 4.2.1 Page Header
```tsx
<header className="flex items-center justify-between">
  <div className="flex flex-col gap-1">
    {/* Breadcrumb */}
    <nav className="flex items-center gap-2 text-sm">
      <Link to="/" className="text-text-secondary hover:text-text-main">Home</Link>
      <span className="text-text-secondary">/</span>
      <span className="text-text-main font-medium">Upload Documents</span>
    </nav>
  </div>

  {/* User Profile & Notifications */}
  <div className="flex items-center gap-4">
    <NotificationButton />
    <UserAvatar />
  </div>
</header>
```

#### 4.2.2 Stats Row
```tsx
<div className="grid grid-cols-1 md:grid-cols-3 gap-4">
  <StatCard
    icon={<MaterialIcon name="description" />}
    label="Total Documents"
    value="1,248"
    badge={<Badge variant="success">+12%</Badge>}
  />
  <StatCard
    icon={<MaterialIcon name="cloud" />}
    label="Storage Used"
    value="4.2 GB"
    subtext="/ 10 GB"
  />
  <StatCard
    icon={<MaterialIcon name="memory" />}
    label="Knowledge Chunks"
    value="85,403"
    badge={<Badge variant="success">+5%</Badge>}
  />
</div>
```

#### 4.2.3 Drag & Drop Upload Zone
```tsx
interface DropZoneProps {
  onFilesSelected: (files: FileList) => void;
  accept?: string;
  maxSize?: number;
}

const DropZone: React.FC<DropZoneProps> = ({ onFilesSelected, accept, maxSize }) => {
  const [isDragging, setIsDragging] = useState(false);

  return (
    <div
      className={`
        flex flex-col items-center gap-5 rounded-2xl border-2 border-dashed
        bg-surface-light/50 dark:bg-surface-dark/50 px-6 py-12
        hover:bg-white dark:hover:bg-surface-dark
        transition-all duration-300 cursor-pointer relative overflow-hidden
        ${isDragging ? 'border-primary bg-primary/5' : 'border-border-light dark:border-border-dark'}
      `}
      onDragOver={(e) => { e.preventDefault(); setIsDragging(true); }}
      onDragLeave={() => setIsDragging(false)}
      onDrop={(e) => {
        e.preventDefault();
        setIsDragging(false);
        onFilesSelected(e.dataTransfer.files);
      }}
    >
      <div className="w-16 h-16 rounded-full bg-primary/20 flex items-center justify-center">
        <MaterialIcon name="cloud_upload" className="text-4xl" />
      </div>

      <div className="flex flex-col items-center gap-1">
        <p className="text-xl font-bold">Drag & Drop files here</p>
        <p className="text-sm text-text-secondary max-w-sm text-center">
          or click to browse from your computer. Supported formats: PDF, DOCX, TXT.
        </p>
      </div>

      <Button variant="primary" icon={<MaterialIcon name="folder_open" />}>
        Browse Files
      </Button>

      <input
        type="file"
        multiple
        accept={accept}
        className="hidden"
      />
    </div>
  );
};
```

#### 4.2.4 Documents Table
```tsx
interface Document {
  id: string;
  name: string;
  uploadDate: string;
  size: string;
  status: 'indexed' | 'processing' | 'error';
  chunks: number;
  type: 'pdf' | 'docx' | 'txt';
}

const DocumentsTable: React.FC<{ documents: Document[] }> = ({ documents }) => {
  const columns = [
    {
      header: 'Name',
      accessor: (row: Document) => (
        <div className="flex items-center gap-3">
          <FileTypeIcon type={row.type} />
          <div className="flex flex-col">
            <p className="text-sm font-bold">{row.name}</p>
            <p className="text-xs text-text-secondary">Folder Name</p>
          </div>
        </div>
      ),
    },
    {
      header: 'Date Uploaded',
      accessor: 'uploadDate',
    },
    {
      header: 'Size',
      accessor: 'size',
    },
    {
      header: 'Status',
      accessor: (row: Document) => <StatusBadge status={row.status} />,
    },
    {
      header: 'Chunks',
      accessor: 'chunks',
    },
    {
      header: 'Actions',
      accessor: () => <RowActions />,
      align: 'right' as const,
    },
  ];

  return <Table data={documents} columns={columns} />;
};
```

#### 4.2.5 Status Badge
```tsx
const StatusBadge: React.FC<{ status: Document['status'] }> = ({ status }) => {
  const config = {
    indexed: {
      label: 'Indexed',
      variant: 'success' as const,
      dot: true,
    },
    processing: {
      label: 'Processing',
      variant: 'warning' as const,
      icon: <MaterialIcon name="sync" className="animate-spin" />,
    },
    error: {
      label: 'Error',
      variant: 'error' as const,
      icon: <MaterialIcon name="error" />,
    },
  };

  const { label, variant, dot, icon } = config[status];

  return (
    <Badge variant={variant} dot={dot}>
      {icon}
      {label}
    </Badge>
  );
};
```

### 4.3 Q&A Chat Interface

**Route:** `/chat` or `/qa`

**Layout:**
- Sidebar (left, 280px)
- Main chat area (flex-1)
- Retrieved context sidebar (right, 320px)

#### 4.3.1 Chat Layout
```tsx
<main className="flex-1 flex flex-col h-full relative min-w-0">
  {/* Header */}
  <ChatHeader />

  {/* Messages Area */}
  <div className="flex-1 overflow-y-auto p-6 pb-32">
    <ChatMessages messages={messages} />
  </div>

  {/* Input Area (Fixed Bottom) */}
  <ChatInput onSend={handleSend} />
</main>

{/* Context Sidebar */}
<aside className="w-[320px] hidden xl:flex">
  <ContextSidebar sources={retrievedSources} />
</aside>
```

#### 4.3.2 Chat Message Components
```tsx
// User Message
const UserMessage: React.FC<{ content: string; avatar: string }> = ({ content, avatar }) => (
  <div className="flex flex-row-reverse gap-4 items-end">
    <Avatar src={avatar} size="md" />
    <div className="max-w-[80%]">
      <div className="bg-surface-light dark:bg-surface-dark p-5 rounded-2xl rounded-br-sm shadow-sm border">
        <p className="text-base leading-relaxed">{content}</p>
      </div>
    </div>
  </div>
);

// AI Message
const AIMessage: React.FC<{
  content: string;
  sources: SourceReference[];
  onCopy: () => void;
  onRegenerate: () => void;
}> = ({ content, sources, onCopy, onRegenerate }) => (
  <div className="flex gap-4 items-start">
    <div className="bg-primary rounded-full size-10 flex items-center justify-center shrink-0">
      <MaterialIcon name="smart_toy" size={24} />
    </div>

    <div className="flex flex-col gap-3 max-w-[90%]">
      <div className="bg-white dark:bg-surface-dark p-6 rounded-2xl rounded-tl-sm shadow-sm border">
        {/* Answer Content */}
        <div className="prose prose-sm max-w-none mb-4">
          <p className="leading-relaxed">{content}</p>
        </div>

        {/* Source Chips */}
        <div className="flex gap-2 flex-wrap mb-4">
          {sources.map(source => (
            <SourceChip key={source.id} source={source} />
          ))}
        </div>

        {/* Actions */}
        <div className="flex items-center gap-2 pt-2 border-t">
          <IconButton icon="content_copy" label="Copy" onClick={onCopy} />
          <IconButton icon="autorenew" label="Regenerate" onClick={onRegenerate} />
          <Divider />
          <IconButton icon="thumb_up" onClick={() => {}} />
          <IconButton icon="thumb_down" onClick={() => {}} />
        </div>
      </div>
    </div>
  </div>
);
```

#### 4.3.3 Source Chip
```tsx
interface SourceReference {
  id: string;
  filename: string;
  type: 'pdf' | 'docx' | 'txt';
}

const SourceChip: React.FC<{ source: SourceReference }> = ({ source }) => (
  <button className="flex items-center gap-2 bg-gray-100 dark:bg-gray-800 px-3 py-1.5 rounded-full border hover:border-primary transition-colors">
    <MaterialIcon name="description" size={16} className="text-text-secondary" />
    <p className="text-xs font-medium">{source.filename}</p>
  </button>
);
```

#### 4.3.4 Chat Input
```tsx
const ChatInput: React.FC<{ onSend: (message: string) => void }> = ({ onSend }) => {
  const [value, setValue] = useState('');

  return (
    <div className="absolute bottom-6 left-0 right-0 px-6">
      <div className="max-w-3xl mx-auto">
        <div className="bg-surface-light dark:bg-surface-dark rounded-2xl shadow-lg border p-2 flex items-end gap-2">
          <IconButton icon="add_circle" />

          <textarea
            value={value}
            onChange={(e) => setValue(e.target.value)}
            placeholder="Ask a question about your documents..."
            className="w-full bg-transparent border-none focus:ring-0 p-3 max-h-[120px] resize-none"
            rows={1}
          />

          <Button
            variant="primary"
            icon={<MaterialIcon name="arrow_upward" />}
            onClick={() => { onSend(value); setValue(''); }}
          />
        </div>
        <p className="text-center text-xs text-text-secondary mt-3">
          AI can make mistakes. Please verify important information.
        </p>
      </div>
    </div>
  );
};
```

#### 4.3.5 Retrieved Context Sidebar
```tsx
interface ContextSource {
  id: string;
  filename: string;
  type: 'pdf' | 'docx';
  page: number;
  matchPercentage: number;
  snippet: string;
  isActive?: boolean;
}

const ContextSidebar: React.FC<{ sources: ContextSource[] }> = ({ sources }) => (
  <aside className="w-[320px] h-full flex flex-col bg-surface-light dark:bg-surface-dark border-l">
    {/* Header */}
    <div className="p-5 border-b flex justify-between items-center">
      <div className="flex items-center gap-2">
        <MaterialIcon name="saved_search" className="text-primary" size={22} />
        <h3 className="font-bold text-sm">Retrieved Context</h3>
      </div>
      <Badge variant="info" size="sm">{sources.length} Sources</Badge>
    </div>

    {/* Source Cards */}
    <div className="flex-1 overflow-y-auto p-4 flex flex-col gap-4">
      {sources.map(source => (
        <ContextCard key={source.id} source={source} />
      ))}
    </div>
  </aside>
);

const ContextCard: React.FC<{ source: ContextSource }> = ({ source }) => (
  <Card
    hover
    className={`p-4 ${source.isActive ? 'ring-2 ring-primary' : ''}`}
  >
    <div className="flex justify-between items-start mb-3">
      <div className="flex items-center gap-2">
        <FileTypeIcon type={source.type} size="sm" />
        <div className="flex flex-col">
          <p className="text-sm font-bold">{source.filename}</p>
          <p className="text-xs text-text-secondary">Page {source.page}</p>
        </div>
      </div>
      <MatchBadge percentage={source.matchPercentage} />
    </div>

    <div className="bg-gray-50 dark:bg-gray-900 rounded-lg p-3 mb-2">
      <p className="text-xs leading-relaxed line-clamp-3">
        {source.snippet}
      </p>
    </div>

    <button className="text-xs font-medium text-primary hover:underline">
      Expand Context
    </button>
  </Card>
);
```

### 4.4 Knowledge Base Page

**Route:** `/knowledge-base`

#### 4.4.1 Search Bar
```tsx
<div className="relative group">
  <div className="absolute inset-y-0 left-0 pl-5 flex items-center pointer-events-none">
    <MaterialIcon name="search" className="text-text-secondary" />
  </div>

  <input
    className="block w-full h-14 pl-14 pr-6 rounded-full border-none bg-white shadow-sm focus:ring-2 focus:ring-primary text-base"
    placeholder="Ask a question, find a policy, or search documents..."
  />

  <div className="absolute inset-y-0 right-2 flex items-center">
    <button className="p-2 rounded-full hover:bg-background-light">
      <MaterialIcon name="tune" size={20} />
    </button>
  </div>
</div>
```

#### 4.4.2 Category Chips
```tsx
const categories = [
  'All Resources',
  'HR Policies',
  'Technical Docs',
  'Sales Playbook',
  'Legal',
  'Brand Assets',
];

<div className="flex gap-3 overflow-x-auto pb-2 scrollbar-hide">
  {categories.map((category, idx) => (
    <button
      key={category}
      className={`
        flex h-10 shrink-0 items-center justify-center rounded-full px-6
        ${idx === 0
          ? 'bg-text-main text-white shadow-sm'
          : 'bg-white border border-border-light hover:border-text-main'}
      `}
    >
      <span className="text-sm font-medium">{category}</span>
    </button>
  ))}
</div>
```

#### 4.4.3 Document Cards
```tsx
interface KnowledgeDocument {
  id: string;
  title: string;
  type: 'pdf' | 'docx' | 'txt';
  category: string;
  updatedAt: string;
}

const DocumentCard: React.FC<{ doc: KnowledgeDocument }> = ({ doc }) => (
  <Card hover className="p-5">
    <div className="flex items-start justify-between mb-4">
      <div className="size-12 rounded-full bg-red-50 flex items-center justify-center">
        <FileTypeIcon type={doc.type} />
      </div>
      <IconButton icon="more_horiz" />
    </div>

    <h4 className="font-bold text-lg mb-1">{doc.title}</h4>

    <div className="flex items-center gap-2 text-sm text-text-secondary mt-3">
      <Badge variant="info" size="sm">{doc.category}</Badge>
      <span>•</span>
      <span>Updated {doc.updatedAt}</span>
    </div>
  </Card>
);
```

### 4.5 Settings Page

**Route:** `/settings`

#### 4.5.1 Tab Navigation
```tsx
const tabs = ['Profile', 'Notifications', 'Integrations', 'Account'];
const [activeTab, setActiveTab] = useState('Profile');

<div className="sticky top-0 z-10 bg-background-light/95 px-8 pb-4 pt-2 backdrop-blur-sm">
  <div className="flex gap-8 border-b border-border-light">
    {tabs.map(tab => (
      <button
        key={tab}
        onClick={() => setActiveTab(tab)}
        className={`
          relative flex flex-col items-center justify-center pb-3 pt-2
          ${activeTab === tab
            ? 'text-text-main dark:text-primary'
            : 'text-text-secondary hover:text-text-main'}
        `}
      >
        <p className="text-sm font-bold tracking-wide">{tab}</p>
        {activeTab === tab && (
          <div className="absolute bottom-[-1px] h-[3px] w-full rounded-t-full bg-primary" />
        )}
      </button>
    ))}
  </div>
</div>
```

#### 4.5.2 Avatar Upload Section
```tsx
<Card className="p-6">
  <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-6">
    <div className="flex items-center gap-5">
      <div className="relative h-24 w-24 rounded-full border-4 border-background-light shadow-sm">
        <img src={avatarUrl} alt="User" className="h-full w-full rounded-full object-cover" />
        <button className="absolute bottom-0 right-0 h-8 w-8 rounded-full bg-white shadow-md hover:bg-gray-50 ring-1 ring-black/5">
          <MaterialIcon name="edit" size={18} />
        </button>
      </div>

      <div className="flex flex-col">
        <p className="text-lg font-bold">{userName}</p>
        <p className="text-sm text-text-secondary">{userEmail}</p>
      </div>
    </div>

    <div className="flex gap-3">
      <Button variant="secondary" size="sm">Remove</Button>
      <Button variant="primary" size="sm">Change Avatar</Button>
    </div>
  </div>
</Card>
```

#### 4.5.3 Toggle Switch
```tsx
interface ToggleProps {
  label: string;
  description?: string;
  checked: boolean;
  onChange: (checked: boolean) => void;
}

const Toggle: React.FC<ToggleProps> = ({ label, description, checked, onChange }) => (
  <div className="flex items-center justify-between py-4">
    <div className="flex flex-col gap-1">
      <p className="font-medium">{label}</p>
      {description && (
        <p className="text-sm text-text-secondary">{description}</p>
      )}
    </div>

    <button
      onClick={() => onChange(!checked)}
      className={`
        relative inline-flex h-6 w-11 flex-shrink-0 cursor-pointer rounded-full border-2 border-transparent
        transition-colors duration-200 ease-in-out focus:outline-none focus:ring-2 focus:ring-primary focus:ring-offset-2
        ${checked ? 'bg-primary' : 'bg-gray-200'}
      `}
    >
      <span
        className={`
          pointer-events-none inline-block h-5 w-5 transform rounded-full bg-white shadow ring-0
          transition duration-200 ease-in-out
          ${checked ? 'translate-x-5' : 'translate-x-0'}
        `}
      />
    </button>
  </div>
);
```

---

## 5. API Integration

### 5.1 API Client Setup

```typescript
// api/client.ts
import axios from 'axios';

const apiClient = axios.create({
  baseURL: process.env.REACT_APP_API_URL || 'http://localhost:8000/api/v1',
  headers: {
    'Content-Type': 'application/json',
  },
});

// Add interceptors for auth, error handling
apiClient.interceptors.request.use((config) => {
  const token = localStorage.getItem('token');
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

apiClient.interceptors.response.use(
  (response) => response,
  (error) => {
    // Handle errors globally
    if (error.response?.status === 401) {
      // Redirect to login
    }
    return Promise.reject(error);
  }
);

export default apiClient;
```

### 5.2 API Endpoints

```typescript
// api/documents.ts
import apiClient from './client';

export interface Document {
  doc_id: string;
  filename: string;
  file_type: string;
  file_size: number;
  upload_date: string;
  chunk_count: number;
  is_indexed: boolean;
}

export const documentsAPI = {
  // List documents
  list: async (params?: { skip?: number; limit?: number }) => {
    const { data } = await apiClient.get<Document[]>('/docs', { params });
    return data;
  },

  // Get single document
  get: async (docId: string) => {
    const { data} = await apiClient.get<Document>(`/docs/${docId}`);
    return data;
  },

  // Upload document
  upload: async (file: File, onProgress?: (percent: number) => void) => {
    const formData = new FormData();
    formData.append('file', file);

    const { data } = await apiClient.post('/docs/upload', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
      onUploadProgress: (progressEvent) => {
        if (progressEvent.total && onProgress) {
          const percent = Math.round((progressEvent.loaded * 100) / progressEvent.total);
          onProgress(percent);
        }
      },
    });
    return data;
  },
};

// api/chat.ts
export interface QuestionRequest {
  question: string;
  doc_ids?: string[];
  top_k?: number;
}

export interface AnswerResponse {
  answer: string;
  sources: Array<{
    doc_id: string;
    doc_name: string;
    chunk_text: string;
    page_number?: number;
    relevance_score: number;
  }>;
  processing_time: number;
}

export const chatAPI = {
  ask: async (request: QuestionRequest) => {
    const { data } = await apiClient.post<AnswerResponse>('/qa/ask', request);
    return data;
  },
};
```

### 5.3 React Query Hooks

```typescript
// hooks/useDocuments.ts
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { documentsAPI } from '../api/documents';

export const useDocuments = (params?: { skip?: number; limit?: number }) => {
  return useQuery({
    queryKey: ['documents', params],
    queryFn: () => documentsAPI.list(params),
  });
};

export const useDocument = (docId: string) => {
  return useQuery({
    queryKey: ['document', docId],
    queryFn: () => documentsAPI.get(docId),
    enabled: !!docId,
  });
};

export const useUploadDocument = () => {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: ({ file, onProgress }: { file: File; onProgress?: (percent: number) => void }) =>
      documentsAPI.upload(file, onProgress),
    onSuccess: () => {
      // Invalidate and refetch documents list
      queryClient.invalidateQueries({ queryKey: ['documents'] });
    },
  });
};

// hooks/useChat.ts
import { useMutation } from '@tanstack/react-query';
import { chatAPI, QuestionRequest } from '../api/chat';

export const useAskQuestion = () => {
  return useMutation({
    mutationFn: (request: QuestionRequest) => chatAPI.ask(request),
  });
};
```

---

## 6. State Management

### 6.1 Global State (Context)

```typescript
// contexts/ThemeContext.tsx
import React, { createContext, useContext, useState, useEffect } from 'react';

type Theme = 'light' | 'dark';

interface ThemeContextType {
  theme: Theme;
  toggleTheme: () => void;
}

const ThemeContext = createContext<ThemeContextType | undefined>(undefined);

export const ThemeProvider: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const [theme, setTheme] = useState<Theme>('light');

  useEffect(() => {
    // Load from localStorage
    const saved = localStorage.getItem('theme') as Theme;
    if (saved) setTheme(saved);

    // Apply to document
    document.documentElement.classList.toggle('dark', theme === 'dark');
  }, [theme]);

  const toggleTheme = () => {
    const newTheme = theme === 'light' ? 'dark' : 'light';
    setTheme(newTheme);
    localStorage.setItem('theme', newTheme);
  };

  return (
    <ThemeContext.Provider value={{ theme, toggleTheme }}>
      {children}
    </ThemeContext.Provider>
  );
};

export const useTheme = () => {
  const context = useContext(ThemeContext);
  if (!context) throw new Error('useTheme must be used within ThemeProvider');
  return context;
};
```

### 6.2 Form State (React Hook Form)

```typescript
import { useForm } from 'react-hook-form';
import { zodResolver } from '@hookform/resolvers/zod';
import { z } from 'zod';

const profileSchema = z.object({
  name: z.string().min(2, 'Name must be at least 2 characters'),
  email: z.string().email('Invalid email address'),
  phone: z.string().optional(),
});

type ProfileFormData = z.infer<typeof profileSchema>;

const ProfileForm = () => {
  const { register, handleSubmit, formState: { errors } } = useForm<ProfileFormData>({
    resolver: zodResolver(profileSchema),
  });

  const onSubmit = (data: ProfileFormData) => {
    console.log(data);
  };

  return (
    <form onSubmit={handleSubmit(onSubmit)}>
      <Input
        label="Name"
        {...register('name')}
        error={errors.name?.message}
      />
      <Input
        label="Email"
        type="email"
        {...register('email')}
        error={errors.email?.message}
      />
      <Button type="submit">Save Changes</Button>
    </form>
  );
};
```

---

## 7. Accessibility

### 7.1 ARIA Labels

```tsx
// All interactive elements must have accessible labels
<button aria-label="Upload document">
  <MaterialIcon name="upload" />
</button>

// For icon-only buttons
<IconButton
  icon="search"
  aria-label="Search documents"
  onClick={handleSearch}
/>

// Navigation
<nav aria-label="Main navigation">
  <a href="/dashboard" aria-current="page">Dashboard</a>
</nav>

// Tables
<table role="table" aria-label="Documents table">
  <thead role="rowgroup">
    <tr role="row">
      <th role="columnheader">Name</th>
    </tr>
  </thead>
</table>
```

### 7.2 Keyboard Navigation

```tsx
// Focus management
const handleKeyDown = (e: React.KeyboardEvent) => {
  if (e.key === 'Enter' || e.key === ' ') {
    e.preventDefault();
    handleClick();
  }
};

<div
  role="button"
  tabIndex={0}
  onKeyDown={handleKeyDown}
  onClick={handleClick}
>
  Clickable Card
</div>

// Focus trap in modals
import { useFocusTrap } from '@mantine/hooks';

const Modal = () => {
  const focusTrapRef = useFocusTrap();

  return (
    <div ref={focusTrapRef} role="dialog" aria-modal="true">
      {/* Modal content */}
    </div>
  );
};
```

### 7.3 Screen Reader Support

```tsx
// Live regions for dynamic content
<div
  role="status"
  aria-live="polite"
  aria-atomic="true"
  className="sr-only"
>
  {uploadProgress}% uploaded
</div>

// Skip to main content
<a
  href="#main-content"
  className="sr-only focus:not-sr-only focus:absolute focus:top-4 focus:left-4"
>
  Skip to main content
</a>
```

---

## 8. Performance

### 8.1 Code Splitting

```tsx
import { lazy, Suspense } from 'react';

const Dashboard = lazy(() => import('./pages/Dashboard'));
const Upload = lazy(() => import('./pages/Upload'));
const Chat = lazy(() => import('./pages/Chat'));

function App() {
  return (
    <Suspense fallback={<LoadingSpinner />}>
      <Routes>
        <Route path="/dashboard" element={<Dashboard />} />
        <Route path="/upload" element={<Upload />} />
        <Route path="/chat" element={<Chat />} />
      </Routes>
    </Suspense>
  );
}
```

### 8.2 Memoization

```tsx
import { memo, useMemo, useCallback } from 'react';

// Memo component to prevent unnecessary re-renders
export const DocumentCard = memo<DocumentCardProps>(({ doc }) => {
  return <Card>{doc.name}</Card>;
});

// Memoize expensive computations
const filteredDocs = useMemo(() => {
  return documents.filter(doc => doc.name.includes(searchTerm));
}, [documents, searchTerm]);

// Memoize callbacks
const handleUpload = useCallback((file: File) => {
  uploadMutation.mutate(file);
}, [uploadMutation]);
```

### 8.3 Virtual Scrolling

```tsx
import { useVirtualizer } from '@tanstack/react-virtual';

const VirtualDocumentList = ({ documents }: { documents: Document[] }) => {
  const parentRef = useRef<HTMLDivElement>(null);

  const virtualizer = useVirtualizer({
    count: documents.length,
    getScrollElement: () => parentRef.current,
    estimateSize: () => 80,
  });

  return (
    <div ref={parentRef} className="h-[600px] overflow-auto">
      <div style={{ height: `${virtualizer.getTotalSize()}px`, position: 'relative' }}>
        {virtualizer.getVirtualItems().map((virtualRow) => (
          <div
            key={virtualRow.index}
            style={{
              position: 'absolute',
              top: 0,
              left: 0,
              width: '100%',
              height: `${virtualRow.size}px`,
              transform: `translateY(${virtualRow.start}px)`,
            }}
          >
            <DocumentRow doc={documents[virtualRow.index]} />
          </div>
        ))}
      </div>
    </div>
  );
};
```

---

## 9. Testing Strategy

### 9.1 Unit Tests (Vitest + React Testing Library)

```typescript
// Button.test.tsx
import { render, screen, fireEvent } from '@testing-library/react';
import { Button } from './Button';

describe('Button', () => {
  it('renders children correctly', () => {
    render(<Button>Click me</Button>);
    expect(screen.getByRole('button', { name: /click me/i })).toBeInTheDocument();
  });

  it('calls onClick when clicked', () => {
    const handleClick = vi.fn();
    render(<Button onClick={handleClick}>Click me</Button>);

    fireEvent.click(screen.getByRole('button'));
    expect(handleClick).toHaveBeenCalledTimes(1);
  });

  it('applies variant classes correctly', () => {
    const { rerender } = render(<Button variant="primary">Primary</Button>);
    expect(screen.getByRole('button')).toHaveClass('bg-primary');

    rerender(<Button variant="secondary">Secondary</Button>);
    expect(screen.getByRole('button')).toHaveClass('bg-surface-light');
  });
});
```

### 9.2 Integration Tests

```typescript
// UploadPage.test.tsx
import { render, screen, waitFor } from '@testing-library/react';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import userEvent from '@testing-library/user-event';
import { UploadPage } from './UploadPage';

const queryClient = new QueryClient();

const wrapper = ({ children }: { children: React.ReactNode }) => (
  <QueryClientProvider client={queryClient}>
    {children}
  </QueryClientProvider>
);

describe('UploadPage', () => {
  it('uploads file successfully', async () => {
    render(<UploadPage />, { wrapper });

    const file = new File(['content'], 'test.pdf', { type: 'application/pdf' });
    const input = screen.getByLabelText(/upload/i);

    await userEvent.upload(input, file);

    await waitFor(() => {
      expect(screen.getByText(/uploaded successfully/i)).toBeInTheDocument();
    });
  });
});
```

### 9.3 E2E Tests (Playwright)

```typescript
// e2e/chat.spec.ts
import { test, expect } from '@playwright/test';

test.describe('Chat Flow', () => {
  test('should ask question and receive answer', async ({ page }) => {
    await page.goto('/chat');

    // Type question
    await page.fill('[placeholder*="Ask a question"]', 'What is the vacation policy?');

    // Submit
    await page.click('[aria-label="Send message"]');

    // Wait for response
    await expect(page.locator('.ai-message')).toBeVisible({ timeout: 10000 });

    // Verify source citations
    await expect(page.locator('.source-chip')).toHaveCount.greaterThan(0);
  });
});
```

---

## 10. File Structure Summary

```
src/
├── components/
│   ├── layout/
│   │   ├── Sidebar.tsx
│   │   ├── Header.tsx
│   │   └── MainLayout.tsx
│   ├── ui/
│   │   ├── Button.tsx
│   │   ├── Card.tsx
│   │   ├── Input.tsx
│   │   ├── Badge.tsx
│   │   ├── Table.tsx
│   │   ├── Toggle.tsx
│   │   └── Tabs.tsx
│   ├── dashboard/
│   │   ├── StatsCard.tsx
│   │   ├── QAHistoryCard.tsx
│   │   └── UsageWidget.tsx
│   ├── upload/
│   │   ├── DropZone.tsx
│   │   ├── DocumentsTable.tsx
│   │   ├── StatusBadge.tsx
│   │   └── FileTypeIcon.tsx
│   ├── chat/
│   │   ├── ChatBubble.tsx
│   │   ├── UserMessage.tsx
│   │   ├── AIMessage.tsx
│   │   ├── SourceChip.tsx
│   │   ├── ContextSidebar.tsx
│   │   ├── ContextCard.tsx
│   │   └── ChatInput.tsx
│   └── knowledge/
│       ├── SearchBar.tsx
│       ├── CategoryChips.tsx
│       └── DocumentCard.tsx
├── pages/
│   ├── Dashboard.tsx
│   ├── Upload.tsx
│   ├── KnowledgeBase.tsx
│   ├── Chat.tsx
│   └── Settings.tsx
├── hooks/
│   ├── useDocuments.ts
│   ├── useChat.ts
│   ├── useUpload.ts
│   └── useTheme.ts
├── api/
│   ├── client.ts
│   ├── documents.ts
│   └── chat.ts
├── types/
│   ├── document.ts
│   ├── chat.ts
│   └── common.ts
├── contexts/
│   ├── ThemeContext.tsx
│   └── AuthContext.tsx
├── utils/
│   ├── formatters.ts
│   └── validators.ts
├── styles/
│   └── globals.css
└── App.tsx
```

---

## 11. Dependencies

```json
{
  "dependencies": {
    "react": "^18.2.0",
    "react-dom": "^18.2.0",
    "react-router-dom": "^6.20.0",
    "@tanstack/react-query": "^5.13.0",
    "axios": "^1.6.2",
    "react-hook-form": "^7.48.2",
    "@hookform/resolvers": "^3.3.2",
    "zod": "^3.22.4",
    "@tanstack/react-virtual": "^3.0.0",
    "clsx": "^2.0.0",
    "tailwind-merge": "^2.1.0"
  },
  "devDependencies": {
    "@types/react": "^18.2.43",
    "@types/react-dom": "^18.2.17",
    "@vitejs/plugin-react": "^4.2.1",
    "typescript": "^5.3.3",
    "vite": "^5.0.7",
    "tailwindcss": "^3.3.6",
    "autoprefixer": "^10.4.16",
    "postcss": "^8.4.32",
    "vitest": "^1.0.4",
    "@testing-library/react": "^14.1.2",
    "@testing-library/user-event": "^14.5.1",
    "@playwright/test": "^1.40.1"
  }
}
```

---

## 12. Implementation Checklist

### Phase 1: Setup & Design System
- [ ] Initialize Vite + React + TypeScript project
- [ ] Configure Tailwind CSS with custom theme
- [ ] Set up Material Icons
- [ ] Create design tokens file
- [ ] Implement base UI components (Button, Card, Input, Badge)

### Phase 2: Layout & Navigation
- [ ] Build Sidebar component
- [ ] Build MainLayout wrapper
- [ ] Implement routing with React Router
- [ ] Add dark mode toggle
- [ ] Responsive layout adjustments

### Phase 3: API Integration
- [ ] Set up Axios client
- [ ] Configure React Query
- [ ] Create API endpoint functions
- [ ] Implement custom hooks for data fetching
- [ ] Add error handling

### Phase 4: Page Implementation
- [ ] Dashboard page + components
- [ ] Upload page + drag-drop + table
- [ ] Q&A chat interface
- [ ] Knowledge Base page
- [ ] Settings page

### Phase 5: Advanced Features
- [ ] File upload with progress
- [ ] Chat streaming responses
- [ ] Virtual scrolling for tables
- [ ] Search functionality
- [ ] Filters and sorting

### Phase 6: Polish
- [ ] Accessibility audit
- [ ] Performance optimization
- [ ] Unit tests
- [ ] Integration tests
- [ ] E2E tests
- [ ] Documentation

---

**End of Comprehensive Technical Specification**

*This document serves as the single source of truth for implementing the AI Business Knowledge Assistant frontend. All measurements, colors, and patterns are extracted from the provided HTML prototypes and design screenshots.*
