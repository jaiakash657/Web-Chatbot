import React from "react";
import CallInterface from "./components/CallInterface";
import "./index.css";

const App = () => {
  return (
    <div className="app-container">
      <h1 className="title">🎙️ Customer Voice Bot</h1>
      <CallInterface />
    </div>
  );
};

export default App;
