import React, { useState, useEffect } from "react";
import MessageBubble from "./MessageBubble";

const ChatWindow = () => {
  const [messages, setMessages] = useState([]);

  useEffect(() => {
    // Simulate live message feed (in integration, replace with websocket updates)
    const sampleMessages = [
      { type: "user", text: "Hi, I need help with my order" },
      { type: "bot", text: "Sure, can you provide your order ID?" },
    ];
    setMessages(sampleMessages);
  }, []);

  return (
    <div className="w-full max-w-xl bg-white border rounded-xl p-4 shadow-lg mb-6">
      <div className="text-lg font-semibold mb-3 text-gray-700">Chat</div>
      <div className="flex flex-col space-y-3 max-h-96 overflow-y-auto">
        {messages.map((msg, i) => (
          <MessageBubble key={i} type={msg.type} text={msg.text} />
        ))}
      </div>
    </div>
  );
};

export default ChatWindow;
