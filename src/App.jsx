import { AuthProvider, useAuth } from './context/AuthContext';
import Login from './components/Login';
import ChatRoom from './components/ChatRoom';
import './styles/App.css';

function AppContent() {
  const { user, loading } = useAuth();

  if (loading) {
    return (
      <div className="app-loading">
        <div className="loading-spinner-ring"></div>
        <p>Loading ShadowChat...</p>
      </div>
    );
  }

  return user ? <ChatRoom /> : <Login />;
}

export default function App() {
  return (
    <AuthProvider>
      <div className="app">
        <AppContent />
      </div>
    </AuthProvider>
  );
}
