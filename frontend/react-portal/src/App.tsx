import React, { useState } from 'react';
import { Header } from './components/Header';
import { GazetteTicker } from './components/GazetteTicker';
import { Navigation } from './components/Navigation';
import { LandingPage } from './components/LandingPage';
import { AuditTerminal } from './components/AuditTerminal';
import { LedgerPage } from './components/LedgerPage';
import { StandardsPage } from './components/StandardsPage';
import { ArchitecturePage } from './components/ArchitecturePage';
import { Footer } from './components/Footer';
import type { TabKey } from './types';

export const App: React.FC = () => {
  const [activeTab, setActiveTab] = useState<TabKey>('landing');

  return (
    <div className="min-h-screen flex flex-col bg-[#F8F9FA] text-[#0F172A] font-sans antialiased selection:bg-[#FF9933]/20">
      {/* Authentic Government of India Header */}
      <Header />

      {/* Official Government of India Gazette Bulletin Ticker */}
      <GazetteTicker onNavigateToStandards={() => setActiveTab('standards')} />

      {/* Main Navigation Bar */}
      <Navigation activeTab={activeTab} onSelectTab={setActiveTab} />

      {/* Main Body Content Container */}
      <main className="flex-1 max-w-7xl w-full mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {activeTab === 'landing' && (
          <LandingPage
            onLaunchTerminal={() => setActiveTab('terminal')}
            onNavigateToLedger={() => setActiveTab('ledger')}
            onNavigateToStandards={() => setActiveTab('standards')}
            onNavigateToArchitecture={() => setActiveTab('architecture')}
          />
        )}

        {activeTab === 'terminal' && (
          <AuditTerminal onNavigateToLedger={() => setActiveTab('ledger')} />
        )}

        {activeTab === 'ledger' && (
          <LedgerPage />
        )}

        {activeTab === 'standards' && (
          <StandardsPage />
        )}

        {activeTab === 'architecture' && (
          <ArchitecturePage />
        )}
      </main>

      {/* Official Government Footer */}
      <Footer />
    </div>
  );
};

export default App;
