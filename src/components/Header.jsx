import { useAuth } from '../context/AuthContext';
import { signOutUser } from '../utils/authHelpers';
import PresenceIndicator from './PresenceIndicator';
import '../styles/Header.css';

export default function Header() {
  const { user } = useAuth();

  const handleSignOut = async () => {
    try {
      await signOutUser();
    } catch (error) {
      console.error('Sign-out failed:', error);
    }
  };

  return (
    <header className="chat-header">
      <div className="header-left">
        <span className="header-logo">💬</span>
        <h1 className="header-title">ShadowChat</h1>
      </div>

      <div className="header-center">
        <PresenceIndicator />
      </div>

      <div className="header-right">
        {user && (
          <div className="header-user">
            {user.photoURL ? (
              <img
                src={user.photoURL}
                alt={user.displayName}
                className="header-avatar"
                referrerPolicy="no-referrer"
              />
            ) : (
              <div className="header-avatar-placeholder">
                {user.displayName?.charAt(0)?.toUpperCase() || '?'}
              </div>
            )}
            <span className="header-username">{user.displayName}</span>
            <button
              className="sign-out-btn"
              onClick={handleSignOut}
              title="Sign out"
            >
              Sign out
            </button>
          </div>
        )}
      </div>
    </header>
  );
}
