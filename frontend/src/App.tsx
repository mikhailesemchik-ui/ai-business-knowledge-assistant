import React from "react";
import { BrowserRouter as Router, Routes, Route } from "react-router-dom";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { MainLayout } from "./components/layout";
import Dashboard from "./pages/Dashboard";

// Create a client for React Query
const queryClient = new QueryClient({
  defaultOptions: {
    queries: {
      refetchOnWindowFocus: false,
      retry: 1,
      staleTime: 5 * 60 * 1000, // 5 minutes
    },
  },
});

// Placeholder pages for routes
const UploadPage: React.FC = () => (
  <div>
    <h1 className="text-4xl font-bold text-text-main">Upload Documents</h1>
    <p className="text-text-secondary mt-2">Coming soon...</p>
  </div>
);

const KnowledgePage: React.FC = () => (
  <div>
    <h1 className="text-4xl font-bold text-text-main">Knowledge Base</h1>
    <p className="text-text-secondary mt-2">Coming soon...</p>
  </div>
);

const ChatPage: React.FC = () => (
  <div>
    <h1 className="text-4xl font-bold text-text-main">Q&A Chat</h1>
    <p className="text-text-secondary mt-2">Coming soon...</p>
  </div>
);

const SettingsPage: React.FC = () => (
  <div>
    <h1 className="text-4xl font-bold text-text-main">Settings</h1>
    <p className="text-text-secondary mt-2">Coming soon...</p>
  </div>
);

function App() {
  return (
    <QueryClientProvider client={queryClient}>
      <Router>
        <MainLayout>
          <Routes>
            <Route path="/" element={<Dashboard />} />
            <Route path="/upload" element={<UploadPage />} />
            <Route path="/knowledge" element={<KnowledgePage />} />
            <Route path="/chat" element={<ChatPage />} />
            <Route path="/settings" element={<SettingsPage />} />
          </Routes>
        </MainLayout>
      </Router>
    </QueryClientProvider>
  );
}

export default App;
