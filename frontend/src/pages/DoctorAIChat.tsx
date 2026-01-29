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
  Search,
  User,
  FileText,
} from "lucide-react";
import { Link } from "react-router-dom";
import { useAuth } from "@/contexts/AuthContext";
import { toast } from "sonner";
import axios from "axios";

/* ===================== TYPES ===================== */

type Message = {
  role: "user" | "assistant";
  content: string;
  timestamp: string;
};

/* ===================== GLOBAL (TS SAFE) ===================== */
declare global {
  interface Window {
    SpeechRecognition?: any;
    webkitSpeechRecognition?: any;
  }
}

/* ===================== COMPONENT ===================== */

const AIChat = () => {
  const { user } = useAuth();
  const API_URL = import.meta.env.VITE_API_URL || "http://localhost:5000";

  /* ===================== STATE ===================== */

  const [messages, setMessages] = useState<Message[]>([
    {
      role: "assistant",
      content:
        "Hello Doctor! I'm your AI clinical assistant with RAG capabilities. You can search for patients to retrieve their appointment history, MRI scans, and medical records. Ask me about treatment options, clinical guidelines, or patient summaries.",
      timestamp: new Date().toISOString(),
    },
  ]);

  const [inputMessage, setInputMessage] = useState("");
  const [isLoading, setIsLoading] = useState(false);
  const [isVoiceMode, setIsVoiceMode] = useState(false);
  const [isRecording, setIsRecording] = useState(false);
  const [isPlaying, setIsPlaying] = useState(false);
  const [interimTranscript, setInterimTranscript] = useState("");
  const [patientQuery, setPatientQuery] = useState("");
  const [selectedPatient, setSelectedPatient] = useState<any>(null);
  const [patientContext, setPatientContext] = useState<any>(null);
  const [showPatientSearch, setShowPatientSearch] = useState(false);

  /* ===================== REFS ===================== */

  const recognitionRef = useRef<any>(null);
  const messagesEndRef = useRef<HTMLDivElement | null>(null);

  const transcriptRef = useRef("");
  const speakingLockRef = useRef(false);
  const submitLockRef = useRef(false);
  const lastInputWasVoiceRef = useRef(false);

  /* ===================== AUTO SCROLL ===================== */

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, isLoading]);

  /* ===================== LOAD VOICES ===================== */

  useEffect(() => {
    const load = () => window.speechSynthesis.getVoices();
    window.speechSynthesis.onvoiceschanged = load;
    load();
  }, []);

  /* ===================== LIMIT TO 4 LINES ===================== */

  const limitToFourLines = useCallback((text: string) => {
    if (!text) return text;

    const parts = text
      .split(/\n|(?<=\.)\s+/) // newline OR sentence
      .map(p => p.trim())
      .filter(Boolean);

    return parts.slice(0, 4).join(" ");
  }, []);

  /* ===================== TEXT TO SPEECH ===================== */

  const speakText = useCallback(
    (text: string) => {
      if (
        !text ||
        speakingLockRef.current ||
        window.speechSynthesis.speaking
      ) {
        return;
      }

      speakingLockRef.current = true;
      setIsPlaying(true);

      try {
        recognitionRef.current?.stop();
      } catch {}

      const utterance = new SpeechSynthesisUtterance(text);
      const voices = window.speechSynthesis.getVoices();

      if (voices.length) {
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
        speakingLockRef.current = false;

        if (isVoiceMode && !isLoading) {
          setTimeout(() => {
            try {
              recognitionRef.current?.start();
            } catch {}
          }, 1500);
        }
      };

      // Chrome fires false errors sometimes — safe ignore
      utterance.onerror = () => {
        setIsPlaying(false);
        speakingLockRef.current = false;
      };

      setTimeout(() => {
        try {
          window.speechSynthesis.speak(utterance);
        } catch {
          setIsPlaying(false);
          speakingLockRef.current = false;
        }
      }, 600);
    },
    [isVoiceMode, isLoading]
  );

    /* ===================== SEND TO AI (useCallback) ===================== */

    const sendToAI = useCallback(async (text: string, patientIdOverride?: number) => {
      if (!text || !text.trim()) return;

      setMessages(prev => [
        ...prev,
        { role: "user", content: text, timestamp: new Date().toISOString() },
      ]);

      setIsLoading(true);

      try {
        const res = await axios.post(`${API_URL}/api/chat/message`, {
          message: text,
          user_id: user?.id,
          mode: "doctor",
          patient_id: patientIdOverride || selectedPatient?.patient_id,
        });

        const reply = limitToFourLines(res.data.response);

        setMessages(prev => [
          ...prev,
          {
            role: "assistant",
            content: reply,
            timestamp: new Date().toISOString(),
          },
        ]);

        if (isVoiceMode || lastInputWasVoiceRef.current) {
          speakText(reply);
        }

        lastInputWasVoiceRef.current = false;
      } catch (err) {
        console.error("AI chat error:", err);
        toast.error("Failed to get AI response");
      } finally {
        setIsLoading(false);
      }
    }, [API_URL, user, selectedPatient, isVoiceMode, speakText, limitToFourLines]);

  /* ===================== PATIENT SEARCH ===================== */

  const searchPatient = async () => {
    if (!patientQuery.trim()) {
      toast.error("Please enter a patient name");
      return;
    }

    try {
      const res = await axios.get(`${API_URL}/api/appointments/search`, {
        params: {
          query: patientQuery,
          doctor_id: user?.id,
        },
      });

      if (res.data.success && res.data.results.length > 0) {
        const patient = res.data.results[0];
        setSelectedPatient(patient);
        
        // Fetch full patient context
        const contextRes = await axios.get(
          `${API_URL}/api/patient-context/${patient.patient_id}`
        );
        
        if (contextRes.data.success) {
          setPatientContext(contextRes.data.context);
          toast.success(`Loaded context for ${patient.patient_name}`);
          
          // Auto-ask about the patient
          sendToAI(`Tell me about patient ${patient.patient_name}`, patient.patient_id);
        }
      } else {
        toast.error("No patient found with that name");
      }
    } catch (error) {
      console.error("Patient search error:", error);
      toast.error("Failed to search for patient");
    }
  };

  
  /* ===================== SPEECH RECOGNITION ===================== */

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
      transcriptRef.current = combined;
      setInterimTranscript(combined);
    };

    recognition.onend = () => {
      setIsRecording(false);
      if (submitLockRef.current) return;

      const text = transcriptRef.current.trim();
      transcriptRef.current = "";
      setInterimTranscript("");

      if (!text) return;

      submitLockRef.current = true;
      lastInputWasVoiceRef.current = true;

      sendToAI(text).finally(() => {
        setTimeout(() => {
          submitLockRef.current = false;
        }, 1200);
      });
    };

    recognition.onerror = () => setIsRecording(false);

    return () => recognition.stop();
  }, [sendToAI]);

  /* ===================== CONTROLS ===================== */

  const startRecording = () => {
    if (isLoading || isPlaying) return;
    try {
      setIsRecording(true);
      transcriptRef.current = "";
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

  /* ===================== UI ===================== */

  return (
    <div className="min-h-screen bg-muted">
      <nav className="border-b bg-card">
        <div className="container flex items-center justify-between py-4">
          <div className="flex items-center gap-4">
            <Link to="/doctor/dashboard">
              <Button variant="ghost" size="sm">
                <ArrowLeft className="h-4 w-4 mr-2" /> Back
              </Button>
            </Link>
            <Activity className="h-6 w-6 text-primary" />
            <h1 className="text-xl font-bold">Doctor AI Assistant (RAG)</h1>
          </div>
          <Button
            variant="outline"
            size="sm"
            onClick={() => setShowPatientSearch(!showPatientSearch)}
          >
            <Search className="h-4 w-4 mr-2" />
            Search Patient
          </Button>
        </div>
      </nav>

      <div className="container max-w-4xl py-6">
        {showPatientSearch && (
          <Card className="p-4 mb-4">
            <h3 className="text-lg font-semibold mb-3 flex items-center gap-2">
              <Search className="h-5 w-5" />
              Search Patient for RAG Context
            </h3>
            <div className="flex gap-2">
              <Input
                placeholder="Enter patient name..."
                value={patientQuery}
                onChange={e => setPatientQuery(e.target.value)}
                onKeyDown={e => e.key === "Enter" && searchPatient()}
              />
              <Button onClick={searchPatient}>
                <Search className="h-4 w-4 mr-2" />
                Search
              </Button>
            </div>
          </Card>
        )}

        {patientContext && (
          <Card className="p-4 mb-4 bg-blue-50 dark:bg-blue-950">
            <h3 className="text-lg font-semibold mb-3 flex items-center gap-2">
              <User className="h-5 w-5" />
              Patient Context (RAG)
            </h3>
            <div className="grid grid-cols-2 gap-4 text-sm">
              <div>
                <p className="font-medium">Name: {patientContext.patient?.name}</p>
                <p>Age: {patientContext.patient?.age || "N/A"} years</p>
                <p>Phone: {patientContext.patient?.phone || "N/A"}</p>
              </div>
              <div>
                <p>Total Scans: {patientContext.summary?.total_scans || 0}</p>
                <p>Total Appointments: {patientContext.summary?.total_appointments || 0}</p>
                <p>Upcoming: {patientContext.summary?.upcoming_appointments || 0}</p>
              </div>
            </div>
            {patientContext.scans?.length > 0 && (
              <div className="mt-3 pt-3 border-t">
                <p className="font-medium mb-2 flex items-center gap-2">
                  <FileText className="h-4 w-4" />
                  Recent Scans:
                </p>
                <ul className="text-xs space-y-1">
                  {patientContext.scans.slice(0, 3).map((scan: any, idx: number) => (
                    <li key={idx}>
                      {scan.date}: {scan.region} - {scan.prediction}
                      {scan.confidence && ` (${scan.confidence}%)`}
                    </li>
                  ))}
                </ul>
              </div>
            )}
            <Button
              variant="ghost"
              size="sm"
              className="mt-3"
              onClick={() => {
                setPatientContext(null);
                setSelectedPatient(null);
              }}
            >
              Clear Context
            </Button>
          </Card>
        )}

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
                  placeholder={
                    selectedPatient
                      ? `Ask about ${selectedPatient.patient_name}...`
                      : "Type to ask about patients, treatments, or search for a patient..."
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
