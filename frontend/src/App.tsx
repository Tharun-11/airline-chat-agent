import { useDispatch, useSelector } from "react-redux";
import type { AppDispatch, RootState } from "./store";
import { askQuestion, setQuery } from "./chatSlice";

export default function App() {
  const dispatch = useDispatch<AppDispatch>();
  const { query, messages, loading, error } = useSelector(
    (state: RootState) => state.chat,
  );

  const submit = (event: React.FormEvent) => {
    event.preventDefault();
    if (query.trim()) {
      dispatch(askQuestion({ query: query.trim(), useGenAi: true }));
      dispatch(setQuery(""));
    }
  };

  return (
    <main className="chat-page">
      <section className="chat-card">
        <header className="chat-header">
          <div className="assistant-avatar">A</div>
          <div>
            <h1>Airline Assistant</h1>
            <p>Online · Usually replies instantly</p>
          </div>
        </header>

        <div className="messages" aria-live="polite">
          {messages.length === 0 && (
            <div className="welcome">
              <h2>How can I help you today?</h2>
              <p>Ask me about refunds, changes, cancellations, baggage, or bookings.</p>
            </div>
          )}
          {messages.map((message) => (
            <div className={`message-row ${message.role}`} key={message.id}>
              {message.role === "assistant" && <div className="message-avatar">A</div>}
              <div className="message-bubble">{message.text}</div>
            </div>
          ))}
          {loading && (
            <div className="message-row assistant">
              <div className="message-avatar">A</div>
              <div className="message-bubble typing" aria-label="Assistant is typing">
                <span />
                <span />
                <span />
              </div>
            </div>
          )}
        </div>

        {error && <p className="error">{error}</p>}
        <form onSubmit={submit} className="composer">
          <textarea
            value={query}
            onChange={(event) => dispatch(setQuery(event.target.value))}
            onKeyDown={(event) => {
              if (event.key === "Enter" && !event.shiftKey) {
                event.preventDefault();
                event.currentTarget.form?.requestSubmit();
              }
            }}
            placeholder="Type your message..."
            rows={1}
            required
          />
          <button type="submit" disabled={loading || !query.trim()}>
            <span aria-hidden="true">➤</span>
            <span className="sr-only">Send message</span>
          </button>
        </form>
      </section>
    </main>
  );
}
