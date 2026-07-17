import { useEffect, useState, useCallback } from 'react';
import { db } from '../firebase';
import { useAuth } from '../context/AuthContext';
import { ref, onValue, set, onDisconnect, serverTimestamp, remove } from 'firebase/database';
import '../styles/Presence.css';

export default function PresenceIndicator() {
  const { user } = useAuth();
  const [onlineUsers, setOnlineUsers] = useState({});
  const [showList, setShowList] = useState(false);

  const presenceRef = useCallback(() => {
    if (!user) return null;
    return ref(db, `presence/${user.uid}`);
  }, [user]);

  // Set up presence
  useEffect(() => {
    if (!user) return;

    const myPresenceRef = presenceRef();
    const connectedRef = ref(db, '.info/connected');

    const connectedUnsub = onValue(connectedRef, (snap) => {
      if (snap.val() === true) {
        // We're connected — set presence
        const userData = {
          displayName: user.displayName,
          photoURL: user.photoURL,
          online: true,
          lastSeen: serverTimestamp(),
        };

        set(myPresenceRef, userData);

        // Set up onDisconnect to remove presence
        onDisconnect(myPresenceRef).remove();
      }
    });

    return () => {
      // Clean up on unmount: remove presence
      remove(myPresenceRef);
      connectedUnsub();
    };
  }, [user, presenceRef]);

  // Listen to all online users
  useEffect(() => {
    const presenceListRef = ref(db, 'presence');

    const unsubscribe = onValue(presenceListRef, (snapshot) => {
      const data = snapshot.val();
      setOnlineUsers(data || {});
    });

    return () => unsubscribe();
  }, []);

  const onlineCount = Object.keys(onlineUsers).length;
  const userList = Object.entries(onlineUsers).map(([uid, data]) => ({
    uid,
    ...data,
  }));

  return (
    <div className="presence-container">
      <button
        className="presence-toggle"
        onClick={() => setShowList(!showList)}
        title={`${onlineCount} user(s) online`}
      >
        <span className="online-dot"></span>
        <span className="online-count">{onlineCount} online</span>
        <span className={`chevron ${showList ? 'open' : ''}`}>▾</span>
      </button>

      {showList && (
        <div className="presence-list">
          {userList.map((u) => (
            <div key={u.uid} className="presence-user">
              {u.photoURL ? (
                <img
                  src={u.photoURL}
                  alt={u.displayName}
                  className="presence-avatar"
                  referrerPolicy="no-referrer"
                />
              ) : (
                <div className="presence-avatar-placeholder">
                  {u.displayName?.charAt(0)?.toUpperCase() || '?'}
                </div>
              )}
              <span className="presence-name">{u.displayName}</span>
              <span className="presence-status">online</span>
            </div>
          ))}
          {userList.length === 0 && (
            <p className="presence-empty">No users online</p>
          )}
        </div>
      )}
    </div>
  );
}
