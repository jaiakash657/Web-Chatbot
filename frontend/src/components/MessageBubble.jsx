import React from "react";

const MessageBubble = ({ type, text }) => (
  <div
    className={`p-3 rounded-lg max-w-[75%] ${
      type === "user"
        ? "bg-blue-500 text-white self-end ml-auto"
        : "bg-gray-200 text-gray-800 self-start"
    }`}
  >
    {text}
  </div>
);

export default MessageBubble;
