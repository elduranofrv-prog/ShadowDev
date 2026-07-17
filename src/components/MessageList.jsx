import { useEffect, useRef, useState } from 'react';
import { db } from '../firebase';
import { ref, onChildAdded, query, limitToLast, orderByChild, get } from 'firebase/database';
import Message from './Message';
import '../styles/MessageList.css';

const MAX_MESSAGES = 100;

export default function MessageList() {
  const [messages, setMessages] = useState([]);
  const [initialLoaded, setInitialLoaded] = useState(false);
  const messagesEndRef = useRef(null);
  const containerRef = useRef(null);
  const [autoScroll, setAutoScroll] = useState(true);

  // Load initial messages (last 100)
  useEffect(() => {
    const messagesRef = ref(db, 'messages');
    const recentQuery = query(messagesRef, orderByChild('timestamp'), limitToLast(MAX_MESSAGES));

    get(recentQuery).then((snapshot) => {
      const data = snapshot.val();
      if (data) {
        const msgs = Object.entries(data).map(([key, val]) => ({
          id: key,
          ...val,
        }));
        // Sort by timestamp ascending
        msgs.sort((a, b) => (a.timestamp || 0) - (b.timestamp || 0));
        setMessages(msgs);
      }
      setInitialLoaded(true);
    });
  }, []);

  // Listen for new messages after initial load
  useEffect(() => {
    if (!initialLoaded) return;

    const messagesRef = ref(db, 'messages');
    const latestTimestamp = messages.length > 0
      ? messages[messages.length - 1].timestamp
      : Date.now() - 1000;

    const newMsgQuery = query(
      messagesRef,
      orderByChild('timestamp'),
      // We start after the latest message we already have.
      // Use startAfter by setting startAt to latestTimestamp + 1
    );

    const unsubscribe = onChildAdded(newMsgQuery, (snapshot) => {
      const data = snapshot.val();
      if (data && data.timestamp > latestTimestamp) {
        const newMsg = { id: snapshot.key, ...data };
        setMessages((prev) => {
          // Avoid duplicates
          if (prev.some((m) => m.id === newMsg.id)) return prev;
          const updated = [...prev, newMsg];
          // Keep only last MAX_MESSAGES
          if (updated.length > MAX_MESSAGES) {
            return updated.slice(updated.length - MAX_MESSAGES);
          }
          return updated;
        });
      }
    });

    return () => unsubscribe();
  }, [initialLoaded, messages]);

  // Auto-scroll to bottom when new messages arrive
  useEffect(() => {
    if (autoScroll && messagesEndRef.current) {
      messagesEndRef.current.scrollIntoView({ behavior: 'smooth' });
    }
  }, [messages, autoScroll]);

  // Detect scroll position to toggle auto-scroll
  const handleScroll = () => {
    if (!containerRef.current) return;
    const { scrollTop, scrollHeight, clientHeight } = containerRef.current;
    const atBottom = scrollHeight - scrollTop - clientHeight < 80;
    setAutoScroll(atBottom);
  };

  if (!initialLoaded) {
    return (
      <div className="message-list-container">
        <div className="message-list-loading">Loading messages...</div>
      </div>
    );
  }

  return (
    <div
      className="message-list-container"
      ref={containerRef}
      onScroll={handleScroll}
    >
      {messages.length === 0 ? (
        <div className="message-list-empty">
          <p>🎉 No messages yet. Be the first to say something!</p>
        </div>
      ) : (
        <div className="message-list">
          {messages.map((msg) => (
            <Message key={msg.id} message={msg} />
          ))}
          <div ref={messagesEndRef} />
        </div>
      )}

      {!autoScroll && (
        <button
          className="scroll-to-bottom-btn"
          onClick={() => {
            setAutoScroll(true);
            messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
          }}
        >
          ↓ New messages
        </button>
      )}
    </div>
  );
}
