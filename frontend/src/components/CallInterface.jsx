import React, { useState, useRef } from "react";
import { startRecording, stopRecording } from "../utils";

const WS_URL = "ws://127.0.0.1:8000/ws/audio";

const CallInterface = () => {
  const [connected, setConnected] = useState(false);
  const [callId] = useState(() => "call_" + Date.now());
  const wsRef = useRef(null);
  const recorderRef = useRef(null);

  const connectWS = () => {
    const ws = new WebSocket(WS_URL);
    wsRef.current = ws;

    ws.onopen = () => {
      console.log("✅ Connected to server");
      setConnected(true);
      ws.send(JSON.stringify({ type: "meta", call_id: callId, action: "start" }));
    };

    ws.onclose = () => {
      console.log("🔴 Disconnected");
      setConnected(false);
      stopRecording(recorderRef);
    };
  };

  const startCall = async () => {
    connectWS();
    const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
    recorderRef.current = await startRecording(stream, wsRef);
  };

  const stopCall = () => {
    stopRecording(recorderRef);
    wsRef.current?.send(JSON.stringify({ type: "event", event: "end_call" }));
    wsRef.current?.close();
  };

  return (
    <div className="flex gap-4 mb-6">
      {!connected ? (
        <button
          onClick={startCall}
          className="bg-green-600 text-white px-6 py-2 rounded-lg shadow-md hover:bg-green-700"
        >
          Start Call
        </button>
      ) : (
        <button
          onClick={stopCall}
          className="bg-red-600 text-white px-6 py-2 rounded-lg shadow-md hover:bg-red-700"
        >
          End Call
        </button>
      )}
    </div>
  );
};

export default CallInterface;
