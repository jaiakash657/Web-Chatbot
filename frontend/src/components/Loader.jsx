import React, { useState, useEffect, useRef } from 'react'

export default function VoiceButton({ onResult }) {
  const [listening, setListening] = useState(false)
  const recognitionRef = useRef(null)
  const support = typeof window !== 'undefined' && ('SpeechRecognition' in window || 'webkitSpeechRecognition' in window)

  useEffect(() => {
    if (!support) return
    const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition
    const rec = new SpeechRecognition()
    rec.lang = 'en-IN'
    rec.interimResults = false
    rec.maxAlternatives = 1

    rec.onresult = (e) => {
      const transcript = e.results[0][0].transcript
      onResult?.(transcript)
    }
    rec.onerror = (e) => {
      console.error('SpeechRecognition error', e)
    }
    rec.onend = () => {
      setListening(false)
    }
    recognitionRef.current = rec
    // cleanup on unmount
    return () => {
      try {
        rec.stop()
      } catch {}
    }
  }, [onResult, support])

  function toggle() {
    if (!support) {
      alert('SpeechRecognition not supported in this browser. Try Chrome on desktop or mobile.')
      return
    }
    if (listening) {
      recognitionRef.current.stop()
      setListening(false)
    } else {
      try {
        recognitionRef.current.start()
        setListening(true)
      } catch (err) {
        console.error(err)
      }
    }
  }

  return (
    <button
      onClick={toggle}
      className={`flex items-center gap-2 px-4 py-2 rounded ${listening ? 'bg-red-500 text-white' : 'bg-gray-800 text-white'}`}
    >
      <svg xmlns="http://www.w3.org/2000/svg" className="h-5 w-5" viewBox="0 0 20 20" fill="currentColor">
        <path d="M10 2a2 2 0 00-2 2v6a2 2 0 104 0V4a2 2 0 00-2-2z" />
        <path d="M5 10a5 5 0 0010 0h-1a4 4 0 01-8 0H5z" />
        <path d="M10 14v3" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" />
      </svg>
      {listening ? 'Listening...' : 'Speak'}
    </button>
  )
}
