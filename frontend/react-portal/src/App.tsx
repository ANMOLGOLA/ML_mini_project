import React, { useState, useCallback } from 'react';
import { WifiOff } from 'lucide-react';
import { Header } from './components/Header';
import { LandingPage } from './components/LandingPage';
import { AuditTerminal } from './components/AuditTerminal';
import { LedgerPage } from './components/LedgerPage';
import { StandardsPage } from './components/StandardsPage';
import { ArchitecturePage } from './components/ArchitecturePage';
import { Footer } from './components/Footer';
import { MobileBottomNav } from './components/MobileBottomNav';
import { usePwaInstall } from './hooks/usePwaInstall';
import type { TabKey } from './types';

const VALID_TABS: TabKey[] = ['landing', 'terminal', 'ledger', 'standards', 'architecture'];

function getInitialTab(): TabKey {
  if (typeof window === 'undefined') return 'landing';
  const param = new URLSearchParams(window.location.search).get('tab') as TabKey | null;
  return param && VALID_TABS.includes(param) ? param : 'landing';
}

export const App: React.FC = () => {
  const [activeTab, setActiveTab] = useState<TabKey>(getInitialTab);
  const pwa = usePwaInstall();

  const handleSelectTab = useCallback((tab: TabKey) => {
    setActiveTab(tab);
    window.scrollTo(0, 0);
  }, []);

  return (
    <div className="min-h-screen flex flex-col w-full bg-[#F2F6FB] text-[#0B1F3A] font-sans antialiased selection:bg-[#FF9933]/25">
      {/* Sovereign Government Header + Desktop Navy Navigation Bar */}
      <Header activeTab={activeTab} onSelectTab={handleSelectTab} />

      {/* Offline Status Bar */}
      {!pwa.isOnline && (
        <div className="bg-amber-500 text-white text-xs font-bold px-4 py-1.5 flex items-center justify-center gap-2">
          <WifiOff className="w-3.5 h-3.5 flex-shrink-0" />
          <span>Offline mode — cached UI available; live audit requires internet.</span>
        </div>
      )}

      {/* Main Content */}
      {activeTab === 'landing' ? (
        <main className="flex-1 w-full">
          <LandingPage
            onLaunchTerminal={() => handleSelectTab('terminal')}
            onNavigateToLedger={() => handleSelectTab('ledger')}
            onNavigateToStandards={() => handleSelectTab('standards')}
            onNavigateToArchitecture={() => handleSelectTab('architecture')}
            pwaInstall={{
              hasNativePrompt: pwa.hasNativePrompt,
              isIos: pwa.isIos,
              isInstalled: pwa.isInstalled,
              dismissed: pwa.dismissed,
              onInstall: () => void pwa.promptInstall(),
              onDismiss: pwa.dismiss,
            }}
          />
        </main>
      ) : (
        <main className="flex-1 max-w-[1360px] w-full mx-auto px-3 sm:px-6 lg:px-8 py-4 sm:py-6">
          {activeTab === 'terminal' && (
            <AuditTerminal onNavigateToLedger={() => handleSelectTab('ledger')} />
          )}

          {activeTab === 'ledger' && <LedgerPage />}

          {activeTab === 'standards' && <StandardsPage />}

          {activeTab === 'architecture' && <ArchitecturePage />}
        </main>
      )}

      {/* Sovereign Navy Footer with Tricolor Wave */}
      <Footer />

      {/* Mobile Native-Style Bottom Tab Navigation */}
      <MobileBottomNav activeTab={activeTab} onSelectTab={handleSelectTab} />
    </div>
  );
};

export default App;
