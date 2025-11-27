import React, { useState, useEffect } from 'react';
import './App.css';
import PipelineBuilder from './components/PipelineBuilder';
import RunPanel from './components/RunPanel';
import Login from './components/Login';
import { authService } from './services/authService';

function App() {
  const [activeTab, setActiveTab] = useState<'builder' | 'runs'>('builder');
  const [isAuthenticated, setIsAuthenticated] = useState(false);
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    setIsAuthenticated(authService.isAuthenticated());
    setIsLoading(false);
  }, []);

  const handleLoginSuccess = () => {
    setIsAuthenticated(true);
  };

  const handleLogout = () => {
    authService.logout();
    setIsAuthenticated(false);
  };

  if (isLoading) {
    return (
      <div className="App">
        <div style={{ textAlign: 'center', padding: '50px' }}>Cargando...</div>
      </div>
    );
  }

  if (!isAuthenticated) {
    return <Login onLoginSuccess={handleLoginSuccess} />;
  }

  return (
    <div className="App">
      <header className="App-header">
        <h1>Loan Orchestrator</h1>
        <nav>
          <button
            className={activeTab === 'builder' ? 'active' : ''}
            onClick={() => setActiveTab('builder')}
          >
            Pipeline Builder
          </button>
          <button
            className={activeTab === 'runs' ? 'active' : ''}
            onClick={() => setActiveTab('runs')}
          >
            Run Panel
          </button>
          <button onClick={handleLogout} className="logout-button">
            Cerrar Sesión
          </button>
        </nav>
      </header>
      <main>
        {activeTab === 'builder' ? <PipelineBuilder /> : <RunPanel />}
      </main>
    </div>
  );
}

export default App;

