import { useState, useRef, useEffect } from 'react';
import { db } from '../firebase';
import { useAuth } from '../context/AuthContext';
import { ref, push, serverTimestamp } from 'firebase/database';
import { containsProfanity } from '../utils/profanityFilter';
import '../styles/MessageInput.css';

export default function MessageInput() {
  const { user } = useAuth();
  const [text, setText] = useState('');
  const [error, setError] = useState('');
  const [sending, setSending] = useState(false);
  const inputRef = useRef(null);

  useEffect(() => {
    if (inputRef.current) {
      inputRef.current.focus();
    }
  }, []);

  const handleSubmit = async (e) => {
    e.preventDefault();

    const trimmed = text.trim();
    if (!trimmed) return;

    // Profanity check
    if (containsProfanity(trimmed)) {
      setError('Please keep it clean! Remove inappropriate language.');
      return;
    }

    // Length check
    if (trimmed.length > 500) {
      setError('Message too long (max 500 characters).');
      return;
    }

    setError('');
    setSending(true);

    try {
      const messagesRef = ref(db, 'messages');
      await push(messagesRef, {
        text: trimmed,
        displayName: user.displayName,
        photoURL: user.photoURL,
        uid: user.uid,
        timestamp: serverTimestamp(),
      });
      setText('');
    } catch (err) {
      console.error('Failed to send message:', err);
      setError('Failed to send message. Please try again.');
    } finally {
      setSending(false);
      inputRef.current?.focus();
    }
  };

  const handleKeyDown = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSubmit(e);
    }
  };

  return (
    <form className="message-input-container" onSubmit={handleSubmit}>
      {error && (
        <div className="input-error">
          <span className="error-icon">⚠️</span>
          <span>{error}</span>
          <button
            type="button"
            className="error-close"
            onClick={() => setError('')}
          >
            ✕
          </button>
        </div>
      )}
      <div className="input-row">
        <input
          ref={inputRef}
          type="text"
          className="message-input"
          placeholder="Type a message..."
          value={text}
          onChange={(e) => {
            setText(e.target.value);
            if (error) setError('');
          }}
          onKeyDown={handleKeyDown}
          maxLength={500}
          disabled={sending}
          autoComplete="off"
        />
        <button
          type="submit"
          className="send-btn"
          disabled={sending || !text.trim()}
          title="Send message"
        >
          {sending ? (
            <span className="sending-spinner">⏳</span>
          ) : (
            <svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
              <line x1="22" y1="2" x2="11" y2="13" />
              <polygon points="22 2 15 22 11 13 2 9 22 2" />
            </svg>
          )}
        </button>
      </div>
      <div className="input-meta">
        <span className="char-count">{text.length}/500</span>
        <span className="input-hint">Press Enter to send</span>
      </div>
    </form>
  );
}
