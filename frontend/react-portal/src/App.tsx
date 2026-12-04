import React, { useState } from 'react';
import { Header } from './components/Header';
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
    <div className="min-h-screen flex flex-col bg-[#F2F6FB] text-[#0B1F3A] font-sans antialiased selection:bg-[#FF9933]/25">
      {/* Sovereign Government Header + Integrated Navy Navigation Bar */}
      <Header activeTab={activeTab} onSelectTab={setActiveTab} />

      {/* Main Content */}
      {activeTab === 'landing' ? (
        <main className="flex-1 w-full">
          <LandingPage
            onLaunchTerminal={() => setActiveTab('terminal')}
            onNavigateToLedger={() => setActiveTab('ledger')}
            onNavigateToStandards={() => setActiveTab('standards')}
            onNavigateToArchitecture={() => setActiveTab('architecture')}
          />
        </main>
      ) : (
        <main className="flex-1 max-w-[1360px] w-full mx-auto px-4 sm:px-6 lg:px-8 py-6">
          {activeTab === 'terminal' && (
            <AuditTerminal onNavigateToLedger={() => setActiveTab('ledger')} />
          )}

          {activeTab === 'ledger' && <LedgerPage />}

          {activeTab === 'standards' && <StandardsPage />}

          {activeTab === 'architecture' && <ArchitecturePage />}
        </main>
      )}

      {/* Sovereign Navy Footer with Tricolor Wave */}
      <Footer />
    </div>
  );
};

export default App;
