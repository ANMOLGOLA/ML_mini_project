import React from 'react';
import { Home, ScanLine, Database, BookOpen, Layers } from 'lucide-react';
import type { TabKey } from '../types';

interface MobileBottomNavProps {
  activeTab: TabKey;
  onSelectTab: (tab: TabKey) => void;
}

export const MobileBottomNav: React.FC<MobileBottomNavProps> = ({ activeTab, onSelectTab }) => {
  const items: Array<{ key: TabKey; label: string; icon: React.ReactNode; live?: boolean }> = [
    { key: 'landing', label: 'Home', icon: <Home className="w-5 h-5" /> },
    { key: 'terminal', label: 'Audit', icon: <ScanLine className="w-5 h-5" />, live: true },
    { key: 'ledger', label: 'Ledger', icon: <Database className="w-5 h-5" /> },
    { key: 'standards', label: 'CTS', icon: <BookOpen className="w-5 h-5" /> },
    { key: 'architecture', label: 'System', icon: <Layers className="w-5 h-5" /> },
  ];

  return (
    <nav
      aria-label="Mobile navigation"
      className="md:hidden fixed bottom-0 inset-x-0 z-40 bg-white/95 backdrop-blur-md border-t border-[#DCE5F0] shadow-[0_-6px_24px_rgba(11,31,58,0.08)] safe-bottom touch-manipulation"
    >
      <div className="grid grid-cols-5 h-16 px-1">
        {items.map((item) => {
          const isActive = activeTab === item.key;
          return (
            <button
              key={item.key}
              type="button"
              onClick={() => onSelectTab(item.key)}
              aria-current={isActive ? 'page' : undefined}
              className={`relative flex flex-col items-center justify-center gap-0.5 rounded-xl my-1 transition-colors ${
                isActive
                  ? 'text-[#0B1F3A] bg-[#E8F1FC]'
                  : 'text-slate-500 active:bg-slate-100'
              }`}
            >
              {isActive && (
                <span className="absolute top-0 left-1/2 -translate-x-1/2 w-8 h-0.5 rounded-full bg-[#F97316]" />
              )}
              <span className="relative">
                {item.icon}
                {item.live && (
                  <span className="absolute -top-0.5 -right-1 w-2 h-2 rounded-full bg-[#16A34A] ring-2 ring-white" />
                )}
              </span>
              <span className={`text-[10px] leading-tight ${isActive ? 'font-extrabold' : 'font-semibold'}`}>
                {item.label}
              </span>
            </button>
          );
        })}
      </div>
    </nav>
  );
};
