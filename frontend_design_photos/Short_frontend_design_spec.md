✅ SHORT FRONTEND DESIGN SPEC FOR CLAUDE (React)

(optimized for high-quality code generation)

App Overview

Build a modern, clean SaaS-style React frontend for the AI Business Knowledge Assistant.
Use the provided UI screenshots as the visual reference.

The app has 5 main pages:

Dashboard

Upload Documents

Knowledge Base

Q&A Chat

Settings

Left sidebar navigation is persistent. Main content scrolls.

🎨 Design Style

Light modern SaaS UI

Rounded cards (16px radius)

Subtle shadows

Clean typography (Inter / SF Pro)

Color accents:

Primary yellow: #FFE900

Text: #1A1A1A

Background: #F7F7F5

🔧 Main Components to Build
1. Sidebar

Logo + app name

Menu items: Dashboard, Upload, Knowledge Base, Q&A, Settings

Highlight active route

User info at bottom

2. Dashboard Page

Sections:

Header with greeting + search bar

Metrics row (4 cards):

Documents Indexed

Chunks Processed

Last Update

System Status

Recent Q&A list (cards with small preview + document source)

Right side widgets:

Upload quick widget

Plan usage widget

3. Upload Documents Page

Sections:

Title + Breadcrumb

Metrics row: total documents, storage used, knowledge chunks

Large drag & drop upload box

Search documents input

Table of uploaded documents:

Name, upload date, size, status (Indexed / Processing), chunks, actions

4. Q&A Page

Three-column layout:

Chat window in the center

Retrieved context panel on the right

Input bar at the bottom

Chat bubble structure:

User bubble (right aligned)

AI bubble (left, includes citations and action buttons: copy, regenerate, thumbs)

Retrieved context cards:

Document title

Match %

Page number

Highlighted text snippet

5. Knowledge Base Page

Sections:

Search bar

Filter chips (All, HR, Technical, Sales, Legal, Brand Assets)

Recent documents cards

Common questions list (accordion)

6. Settings Page

Tabs:

Profile

Notifications

Integrations

Account

Profile includes:

Avatar & user info

Personal info fields

AI preferences: toggles (auto-cite, creative mode)

📐 Responsive Behavior

Desktop: full layout

Tablet: sidebar collapses

Mobile: top navigation, single-column layout

🧩 State Management

Use React Query for API calls:

/api/v1/docs

/api/v1/docs/upload

/api/v1/qa/ask

🔌 API Integration Expectations

Upload uses FormData with progress

Q&A renders chat message with loading animation

Retrieved context appears alongside AI answer

🗂 Recommended File Structure
src/
 ├── components/
 ├── pages/ (or Next.js /app directory)
 ├── api/
 ├── hooks/
 ├── types/
 └── styles/

⭐ Instruction for Claude

Build the frontend to match these specifications and match the visual style of the provided UI screenshots. Use reusable components, modern React patterns, and clean TypeScript code.