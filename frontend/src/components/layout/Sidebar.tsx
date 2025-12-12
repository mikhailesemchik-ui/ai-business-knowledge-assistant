import React from "react";
import { NavLink } from "react-router-dom";

interface NavItem {
  label: string;
  icon: string;
  path: string;
}

const navItems: NavItem[] = [
  { label: "Dashboard", icon: "dashboard", path: "/" },
  { label: "Upload Documents", icon: "upload_file", path: "/upload" },
  { label: "Knowledge Base", icon: "library_books", path: "/knowledge" },
  { label: "Q&A", icon: "chat_bubble", path: "/chat" },
  { label: "Settings", icon: "settings", path: "/settings" },
];

const Sidebar: React.FC = () => {
  return (
    <aside className="w-72 h-full flex flex-col border-r border-border-light dark:border-border-dark bg-surface-light dark:bg-surface-dark hidden md:flex shrink-0">
      {/* Logo Section */}
      <div className="p-6 flex items-center gap-3">
        <div
          className="bg-primary rounded-full size-10 shrink-0 flex items-center justify-center"
          aria-label="AI Business Knowledge Assistant Logo"
        >
          <span className="material-symbols-outlined text-black text-[24px] font-bold">
            psychology
          </span>
        </div>
        <div className="flex flex-col">
          <h1 className="text-text-main text-sm font-bold leading-tight">
            AI Business Knowledge
          </h1>
          <p className="text-text-secondary text-xs font-normal">
            Enterprise Assistant
          </p>
        </div>
      </div>

      {/* Navigation */}
      <nav className="flex-1 px-4 py-2 flex flex-col gap-2 overflow-y-auto">
        {navItems.map((item) => (
          <NavLink
            key={item.path}
            to={item.path}
            className={({ isActive }) =>
              isActive
                ? "flex items-center gap-3 px-4 py-3 rounded-full bg-primary text-black shadow-sm"
                : "flex items-center gap-3 px-4 py-3 rounded-full hover:bg-background-light dark:hover:bg-background-dark transition-colors group text-text-main"
            }
          >
            {({ isActive }) => (
              <>
                <span
                  className={`material-symbols-outlined ${
                    isActive
                      ? "text-black font-semibold"
                      : "text-text-secondary group-hover:text-text-main"
                  }`}
                >
                  {item.icon}
                </span>
                <span
                  className={`text-sm ${
                    isActive ? "font-bold" : "font-medium"
                  }`}
                >
                  {item.label}
                </span>
              </>
            )}
          </NavLink>
        ))}
      </nav>

      {/* Logout Section */}
      <div className="p-4 mt-auto border-t border-border-light dark:border-border-dark">
        <button className="flex items-center gap-3 px-4 py-3 rounded-full hover:bg-background-light dark:hover:bg-background-dark transition-colors group w-full text-left">
          <span className="material-symbols-outlined text-text-secondary group-hover:text-text-main">
            logout
          </span>
          <span className="text-text-main text-sm font-medium">Log Out</span>
        </button>
      </div>
    </aside>
  );
};

export default Sidebar;
