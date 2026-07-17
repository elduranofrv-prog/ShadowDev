import Header from './Header';
import MessageList from './MessageList';
import MessageInput from './MessageInput';
import '../styles/ChatRoom.css';

export default function ChatRoom() {
  return (
    <div className="chat-room">
      <Header />
      <MessageList />
      <MessageInput />
    </div>
  );
}
