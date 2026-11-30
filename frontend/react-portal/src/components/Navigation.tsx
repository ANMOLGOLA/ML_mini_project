import React from 'react';
import { Home, ScanLine, FileText, BookOpen } from 'lucide-react';

export type TabKey = 'landing' | 'terminal' | 'ledger' | 'standards';

interface NavigationProps {
  activeTab: TabKey;
  onSelectTab: (tab: TabKey) => void;
}

export const Navigation: React.FC<NavigationProps> = ({ activeTab, onSelectTab }) => {
  const navItems: Array<{ key: TabKey; label: string; icon: React.ReactNode }> = [
    { key: 'landing', label: 'National CTS Portal Home', icon: <Home className="w-4 h-4" /> },
    { key: 'terminal', label: 'Live Cheque Audit Terminal', icon: <ScanLine className="w-4 h-4" /> },
    { key: 'ledger', label: 'Clearing Analytics & Ledger', icon: <FileText className="w-4 h-4" /> },
    { key: 'standards', label: 'CTS-2010 Regulatory Standards', icon: <BookOpen className="w-4 h-4" /> },
  ];

  return (
    <nav className="bg-[#0A2540] shadow-sm">
      <div className="max-w-7xl mx-auto px-4 md:px-8 flex space-x-1 overflow-x-auto">
        {navItems.map((item) => {
          const isActive = activeTab === item.key;
          return (
            <button
              key={item.key}
              onClick={() => onSelectTab(item.key)}
              className={`flex items-center space-x-2 py-3 px-4 text-xs md:text-sm font-semibold transition-colors duration-150 whitespace-nowrap border-b-2 ${
                isActive
                  ? 'text-white border-[#FF9933] bg-white/10'
                  : 'text-slate-300 border-transparent hover:text-white hover:bg-white/5'
              }`}
            >
              <span>{item.icon}</span>
              <span>{item.label}</span>
            </button>
          );
        })}
      </div>
    </nav>
  );
};
