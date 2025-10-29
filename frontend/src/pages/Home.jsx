import React, { useState } from "react";
import CallInterface from "../components/CallInterface";
import ChatWindow from "../components/ChatWindow";
import SummaryPanel from "../components/SummaryPanel";

const Home = () => {
  const [conversation, setConversation] = useState([]);
  const [summary, setSummary] = useState(null);
  const [isCalling, setIsCalling] = useState(false);

  // Add a message to the chat window
  const addMessage = (role, text) => {
    setConversation((prev) => [...prev, { role, text }]);
  };

  // Send conversation to backend for summary
  const getSummary = async () => {
    try {
      const res = await fetch("http://127.0.0.1:8000/summary", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          call_id: "1234",
          conversation,
        }),
      });
      const data = await res.json();
      if (data.ok) {
        setSummary(data.summary);
      } else {
        setSummary({ summary_text: "No summary available." });
      }
    } catch (err) {
      console.error(err);
      setSummary({ summary_text: "Error fetching summary." });
    }
  };

  return (
    <div className="grid grid-cols-1 md:grid-cols-3 gap-6 w-full max-w-6xl">
      {/* Call Panel */}
      <div className="col-span-1">
        <CallInterface
          isCalling={isCalling}
          setIsCalling={setIsCalling}
          addMessage={addMessage}
        />
      </div>

      {/* Chat Window */}
      <div className="col-span-1">
        <ChatWindow conversation={conversation} addMessage={addMessage} />
      </div>

      {/* Summary Panel */}
      <div className="col-span-1">
        <SummaryPanel summary={summary} getSummary={getSummary} />
      </div>
    </div>
  );
};

export default Home;
