import { useAuth } from '../context/AuthContext';
import { formatMessageTime } from '../utils/timeUtils';
import '../styles/Message.css';

export default function Message({ message }) {
  const { user } = useAuth();

  const isOwn = user && message.uid === user.uid;

  return (
    <div className={`message ${isOwn ? 'message-own' : 'message-other'}`}>
      {!isOwn && (
        <div className="message-avatar-wrapper">
          {message.photoURL ? (
            <img
              src={message.photoURL}
              alt={message.displayName}
              className="message-avatar"
              referrerPolicy="no-referrer"
            />
          ) : (
            <div className="message-avatar-placeholder">
              {message.displayName?.charAt(0)?.toUpperCase() || '?'}
            </div>
          )}
        </div>
      )}

      <div className="message-content">
        {!isOwn && (
          <span className="message-author">{message.displayName}</span>
        )}
        <div className="message-bubble">
          <p className="message-text">{message.text}</p>
        </div>
        <span className="message-time">
          {formatMessageTime(message.timestamp)}
        </span>
      </div>

      {isOwn && (
        <div className="message-avatar-wrapper">
          {message.photoURL ? (
            <img
              src={message.photoURL}
              alt={message.displayName}
              className="message-avatar"
              referrerPolicy="no-referrer"
            />
          ) : (
            <div className="message-avatar-placeholder">
              {message.displayName?.charAt(0)?.toUpperCase() || '?'}
            </div>
          )}
        </div>
      )}
    </div>
  );
}
