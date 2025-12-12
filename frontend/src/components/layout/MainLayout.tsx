import React from "react";
import Sidebar from "./Sidebar";

interface MainLayoutProps {
  children: React.ReactNode;
}

const MainLayout: React.FC<MainLayoutProps> = ({ children }) => {
  return (
    <div className="flex h-screen w-full overflow-hidden">
      <Sidebar />
      <main className="flex-1 h-full overflow-y-auto bg-background-light dark:bg-background-dark">
        <div className="max-w-[1200px] mx-auto px-6 py-8 md:px-12 md:py-10">
          {children}
        </div>
      </main>
    </div>
  );
};

export default MainLayout;
