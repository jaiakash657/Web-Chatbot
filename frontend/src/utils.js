export async function startRecording(stream, wsRef) {
  const mediaRecorder = new MediaRecorder(stream, { mimeType: "audio/webm" });

  mediaRecorder.addEventListener("dataavailable", async (e) => {
    if (e.data.size > 0 && wsRef.current?.readyState === WebSocket.OPEN) {
      const arrayBuffer = await e.data.arrayBuffer();
      wsRef.current.send(arrayBuffer);
    }
  });

  mediaRecorder.start(250); // send chunks every 250ms
  return mediaRecorder;
}

export function stopRecording(recorderRef) {
  recorderRef.current?.stop();
}
