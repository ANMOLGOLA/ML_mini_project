import React from 'react';
import { Home, ScanLine, FileText, BookOpen, Cpu } from 'lucide-react';
import type { TabKey } from '../types';

interface NavigationProps {
  activeTab: TabKey;
  onSelectTab: (tab: TabKey) => void;
}

export const Navigation: React.FC<NavigationProps> = ({ activeTab, onSelectTab }) => {
  const navItems: Array<{ key: TabKey; label: string; icon: React.ReactNode; badge?: string }> = [
    { key: 'landing', label: 'National Portal Home', icon: <Home className="w-4 h-4" /> },
    { key: 'terminal', label: 'Live Cheque Audit Terminal', icon: <ScanLine className="w-4 h-4" />, badge: 'LIVE' },
    { key: 'ledger', label: 'Clearing Analytics & Ledger', icon: <FileText className="w-4 h-4" /> },
    { key: 'standards', label: 'CTS-2010 Regulatory Standards', icon: <BookOpen className="w-4 h-4" /> },
    { key: 'architecture', label: 'AI & Pipeline Architecture', icon: <Cpu className="w-4 h-4" /> },
  ];

  return (
    <nav className="bg-[#0A2540] border-b border-slate-800 shadow-sm sticky top-0 z-40">
      <div className="max-w-7xl mx-auto px-4 md:px-8 flex space-x-1 overflow-x-auto py-1">
        {navItems.map((item) => {
          const isActive = activeTab === item.key;
          return (
            <button
              key={item.key}
              onClick={() => onSelectTab(item.key)}
              className={`flex items-center space-x-2 py-2.5 px-3.5 rounded-lg text-xs md:text-sm font-semibold transition-all duration-150 whitespace-nowrap relative ${
                isActive
                  ? 'text-white bg-white/15 shadow-sm border border-white/20'
                  : 'text-slate-300 hover:text-white hover:bg-white/5'
              }`}
            >
              <span className={isActive ? 'text-[#FF9933]' : 'text-slate-400'}>{item.icon}</span>
              <span>{item.label}</span>
              {item.badge && (
                <span className="ml-1.5 px-1.5 py-0.2 rounded-full text-[9px] font-black uppercase bg-[#138808] text-white">
                  {item.badge}
                </span>
              )}
              {isActive && (
                <span className="absolute bottom-0 left-3 right-3 h-0.5 bg-[#FF9933] rounded-t-full" />
              )}
            </button>
          );
        })}
      </div>
    </nav>
  );
};
