import { useState, useRef, useEffect, useCallback } from "react";
import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import {
  Activity,
  Send,
  Mic,
  MicOff,
  ArrowLeft,
  Volume2,
  Radio,
} from "lucide-react";
import { Link } from "react-router-dom";
import { useAuth } from "@/contexts/AuthContext";
import { toast } from "sonner";
import axios from "axios";

/* -------------------- TYPES -------------------- */

type Message = {
  role: "user" | "assistant";
  content: string;
  timestamp: string;
};

/* -------------------- GLOBAL FIX (TS SAFE) -------------------- */
declare global {
  interface Window {
    SpeechRecognition?: any;
    webkitSpeechRecognition?: any;
  }
}

/* -------------------- COMPONENT -------------------- */

const AIChat = () => {
  const { user } = useAuth();
  const API_URL = import.meta.env.VITE_API_URL || "http://localhost:5000";

  /* -------------------- STATE -------------------- */

  const [messages, setMessages] = useState<Message[]>([
    {
      role: "assistant",
      content:
        "Hello! I’m your AI spine health assistant. Ask me about MRI results, spine conditions, or treatment options.",
      timestamp: new Date().toISOString(),
    },
  ]);

  const [inputMessage, setInputMessage] = useState("");
  const [isLoading, setIsLoading] = useState(false);
  const [isVoiceMode, setIsVoiceMode] = useState(false);
  const [isRecording, setIsRecording] = useState(false);
  const [isPlaying, setIsPlaying] = useState(false);
  const [interimTranscript, setInterimTranscript] = useState("");

  /* -------------------- REFS -------------------- */

  const recognitionRef = useRef<any>(null);
  const messagesEndRef = useRef<HTMLDivElement | null>(null);
  const accumulatedTranscriptRef = useRef("");
  const ttsLockRef = useRef(false);
  const voiceSubmitLockRef = useRef(false);

  /* -------------------- AUTO SCROLL -------------------- */

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, isLoading]);

  /* -------------------- LOAD VOICES (CRITICAL) -------------------- */

  useEffect(() => {
    const loadVoices = () => window.speechSynthesis.getVoices();
    window.speechSynthesis.onvoiceschanged = loadVoices;
    loadVoices();
  }, []);

  /* -------------------- TEXT TO SPEECH -------------------- */

  const speakText = useCallback(
    (text: string) => {
      if (!text || ttsLockRef.current) return;

      ttsLockRef.current = true;
      setIsPlaying(true);

      try {
        recognitionRef.current?.stop();
      } catch {}

      const utterance = new SpeechSynthesisUtterance(text);

      const voices = window.speechSynthesis.getVoices();
      if (voices.length > 0) {
        utterance.voice =
          voices.find(v =>
            /Google UK English|Google US English|Samantha|Female/i.test(v.name)
          ) || voices[0];
      }

      utterance.rate = 1.05;
      utterance.pitch = 1;
      utterance.volume = 1;

      utterance.onend = () => {
        setIsPlaying(false);
        ttsLockRef.current = false;

        if (isVoiceMode && !isLoading) {
          setTimeout(() => {
            try {
              recognitionRef.current?.start();
            } catch {}
          }, 1200);
        }
      };

      utterance.onerror = e => {
        console.warn("Speech synthesis warning:", e);
        setIsPlaying(false);
        ttsLockRef.current = false;
      };

      setTimeout(() => {
        try {
          window.speechSynthesis.speak(utterance);
        } catch (e) {
          console.error("Speak failed", e);
          setIsPlaying(false);
          ttsLockRef.current = false;
        }
      }, 800);
    },
    [isVoiceMode, isLoading]
  );

  /* -------------------- SEND TO AI -------------------- */

  const sendToAI = async (text: string) => {
    if (!text.trim()) return;

    setMessages(prev => [
      ...prev,
      { role: "user", content: text, timestamp: new Date().toISOString() },
    ]);

    setIsLoading(true);

    try {
      const res = await axios.post(`${API_URL}/api/chat/message`, {
        message: text,
        user_id: user?.id,
        mode: "patient",
      });

      const reply = res.data.response;

      setMessages(prev => [
        ...prev,
        {
          role: "assistant",
          content: reply,
          timestamp: new Date().toISOString(),
        },
      ]);

      if (isVoiceMode) speakText(reply);
    } catch {
      toast.error("Failed to get AI response");
    } finally {
      setIsLoading(false);
    }
  };

  /* -------------------- SPEECH RECOGNITION -------------------- */

  useEffect(() => {
    const SR = window.SpeechRecognition || window.webkitSpeechRecognition;
    if (!SR) return;

    const recognition = new SR();
    recognitionRef.current = recognition;

    recognition.continuous = true;
    recognition.interimResults = true;
    recognition.lang = "en-US";

    recognition.onresult = (e: any) => {
      let interim = "";
      let final = "";

      for (let i = 0; i < e.results.length; i++) {
        const txt = e.results[i][0].transcript;
        e.results[i].isFinal ? (final += txt) : (interim += txt);
      }

      const combined = (final + " " + interim).trim();
      accumulatedTranscriptRef.current = combined;
      setInterimTranscript(combined);
    };

    recognition.onend = () => {
      setIsRecording(false);

      if (voiceSubmitLockRef.current) return;

      const text = accumulatedTranscriptRef.current.trim();
      accumulatedTranscriptRef.current = "";
      setInterimTranscript("");

      if (!text) return;

      voiceSubmitLockRef.current = true;

      sendToAI(text).finally(() => {
        setTimeout(() => {
          voiceSubmitLockRef.current = false;
        }, 1200);
      });
    };

    recognition.onerror = () => setIsRecording(false);

    return () => recognition.stop();
  }, []);

  /* -------------------- CONTROLS -------------------- */

  const startRecording = () => {
    if (isLoading || isPlaying) return;
    try {
      setIsRecording(true);
      accumulatedTranscriptRef.current = "";
      recognitionRef.current?.start();
    } catch {}
  };

  const stopRecording = () => {
    try {
      recognitionRef.current?.stop();
    } catch {}
  };

  const toggleVoiceMode = () => {
    setIsVoiceMode(v => !v);
    setInterimTranscript("");
  };

  /* -------------------- UI -------------------- */

  return (
    <div className="min-h-screen bg-muted">
      <nav className="border-b bg-card">
        <div className="container flex items-center gap-4 py-4">
          <Link to="/patient/dashboard">
            <Button variant="ghost" size="sm">
              <ArrowLeft className="h-4 w-4 mr-2" /> Back
            </Button>
          </Link>
          <Activity className="h-6 w-6 text-primary" />
          <h1 className="text-xl font-bold">AI Treatment Chat</h1>
        </div>
      </nav>

      <div className="container max-w-4xl py-6">
        <Card className="flex flex-col h-[75vh]">
          <div className="flex-1 overflow-y-auto p-4 space-y-4">
            {messages.map((m, i) => (
              <div
                key={i}
                className={`flex ${
                  m.role === "user" ? "justify-end" : "justify-start"
                }`}
              >
                <div
                  className={`rounded-lg p-3 max-w-[80%] ${
                    m.role === "user"
                      ? "bg-primary text-primary-foreground"
                      : "bg-muted"
                  }`}
                >
                  {m.content}
                </div>
              </div>
            ))}
            <div ref={messagesEndRef} />
          </div>

          <div className="border-t p-4 space-y-2">
            {interimTranscript && (
              <div className="text-sm italic text-muted-foreground">
                {interimTranscript}
              </div>
            )}

            {!isVoiceMode ? (
              <div className="flex gap-2">
                <Input
                  value={inputMessage}
                  onChange={e => setInputMessage(e.target.value)}
                  onKeyDown={e =>
                    e.key === "Enter" && sendToAI(inputMessage)
                  }
                />
                <Button onClick={() => sendToAI(inputMessage)}>
                  <Send className="h-4 w-4" />
                </Button>
              </div>
            ) : (
              <Button
                onMouseDown={startRecording}
                onMouseUp={stopRecording}
                className={`w-full ${
                  isRecording ? "bg-red-500" : "bg-green-600"
                }`}
              >
                {isRecording ? <MicOff /> : <Mic />}
                <span className="ml-2">
                  {isRecording ? "Release to Send" : "Hold to Speak"}
                </span>
              </Button>
            )}

            <Button
              variant="outline"
              size="sm"
              onClick={toggleVoiceMode}
              className="w-full"
            >
              <Radio className="h-4 w-4 mr-2" />
              {isVoiceMode ? "Disable Voice Mode" : "Enable Voice Mode"}
            </Button>

            {isPlaying && (
              <div className="text-sm text-muted-foreground flex items-center gap-2">
                <Volume2 className="h-4 w-4 animate-pulse" />
                Speaking…
              </div>
            )}
          </div>
        </Card>
      </div>
    </div>
  );
};

export default AIChat;
