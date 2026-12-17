
import { useEffect, useRef, useState } from 'react';
import BrandLogo from './components/branding/BrandLogo';
import './App.css';

type Theme = 'light' | 'dark';
type CommunicationMode = 'text' | 'voice';
type VoiceStatus = 'idle' | 'listening';
type SpeechRecognitionResult = {
  transcript: string;
};

type SpeechRecognitionEvent = {
  resultIndex: number;
  results: ArrayLike<ArrayLike<SpeechRecognitionResult>>;
};

type SpeechRecognitionErrorEvent = {
  error: string;
};

type SpeechRecognitionInstance = {
  lang: string;
  interimResults: boolean;
  continuous: boolean;
  onresult: ((event: SpeechRecognitionEvent) => void) | null;
  onerror: ((event: SpeechRecognitionErrorEvent) => void) | null;
  onend: (() => void) | null;
  start: () => void;
  stop: () => void;
};

type SpeechRecognitionConstructor = new () => SpeechRecognitionInstance;

type SpeechWindow = Window & {
  SpeechRecognition?: SpeechRecognitionConstructor;
  webkitSpeechRecognition?: SpeechRecognitionConstructor;
};

type ChatMessage = {
  role: 'user' | 'assistant';
  content: string;
};

function getInitialTheme(): Theme {
  const savedTheme = localStorage.getItem('ai-consultant-theme');

  if (savedTheme === 'light' || savedTheme === 'dark') {
    return savedTheme;
  }

  return window.matchMedia('(prefers-color-scheme: dark)').matches
    ? 'dark'
    : 'light';
}

function App() {
  const [theme, setTheme] = useState<Theme>(getInitialTheme);
  const [message, setMessage] = useState('');
  const messagesEndRef = useRef<HTMLDivElement>(null);
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [isLoading, setIsLoading] = useState(false);
  const [sessionId, setSessionId] = useState<string | null>(null);
  const [communicationMode, setCommunicationMode] =
  useState<CommunicationMode>('text');
  const [voiceStatus, setVoiceStatus] = useState<VoiceStatus>('idle');
 const speechWindow = window as SpeechWindow;

const SpeechRecognitionAPI =
  speechWindow.SpeechRecognition ||
  speechWindow.webkitSpeechRecognition;

const speechSupported = Boolean(SpeechRecognitionAPI);
 

  const recognitionRef = useRef<SpeechRecognitionInstance | null>(null);
  

  useEffect(() => {
    document.documentElement.setAttribute('data-theme', theme);
    localStorage.setItem('ai-consultant-theme', theme);
  }, [theme]);

  const toggleTheme = () => {
    setTheme((current) => current === 'light' ? 'dark' : 'light');
  };

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({
      behavior: 'smooth',
      block: 'end'
    });
  }, [messages, isLoading]);

 
  const startVoiceRecognition = () => {
  const speechWindow = window as SpeechWindow;

  const SpeechRecognitionAPI =
    speechWindow.SpeechRecognition ||
    speechWindow.webkitSpeechRecognition;

  if (!SpeechRecognitionAPI) {
  console.warn('Speech recognition is not supported in this browser.');
  return;
}

  const recognition = new SpeechRecognitionAPI();

  recognition.lang = 'es-ES';
  recognition.interimResults = true;
  recognition.continuous = false;

  recognition.onresult = (event) => {
    const transcript = Array.from(event.results)
      .map((result) => result[0].transcript)
      .join('');

    setMessage(transcript);
  };

  recognition.onerror = (event) => {
    console.error('Voice recognition error:', event.error);
    setVoiceStatus('idle');
  };

  recognition.onend = () => {
    setVoiceStatus('idle');
  };

  recognitionRef.current = recognition;
  setVoiceStatus('listening');

  try {
    recognition.start();
  } catch (error) {
    console.error('Could not start voice recognition:', error);
    setVoiceStatus('idle');
  }
};


const stopVoiceRecognition = () => {
  recognitionRef.current?.stop();
  setVoiceStatus('idle');
};

  const sendMessage = async () => {
  const trimmedMessage = message.trim();

  if (!trimmedMessage || isLoading) return;

  // Mostrar inmediatamente el mensaje del usuario.
  setMessages((previous) => [
    ...previous,
    { role: 'user', content: trimmedMessage }
  ]);

  setMessage('');
  setIsLoading(true);

  try {
    const apiResponse = await fetch(
  `${import.meta.env.VITE_API_URL}/api/chat`,
      {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json'
        },
        body: JSON.stringify({
          message: trimmedMessage,
          session_id: sessionId
        })
      }
    );

    const data = await apiResponse.json();

    if (!apiResponse.ok) {
      throw new Error(data.error || 'Error al comunicarse con el servidor.');
    }

    // Guardar el identificador de la conversación.
    setSessionId(data.session_id);
    localStorage.setItem('ai-consultant-session-id', data.session_id);

    // Mostrar la respuesta de Luna.
    setMessages((previous) => [
      ...previous,
      { role: 'assistant', content: data.response }
    ]);

  } catch (error) {
    console.error('Chat error:', error);

    setMessages((previous) => [
      ...previous,
      {
        role: 'assistant',
        content: 'No he podido conectar con el servidor. Inténtalo de nuevo.'
      }
    ]);

  } finally {
    setIsLoading(false);
  }
};

  return (
    <div className="app">

      {/* Header */}
      <header className="app-header">

        <div className="app-header__brand">
          <BrandLogo />
        </div>

        <div className="app-header__actions">

          <div className="communication-switch" aria-label="Modo de comunicación">

  <button
    type="button"
    className={`communication-switch__button ${
      communicationMode === 'text' ? 'is-active' : ''
    }`}
    onClick={() => setCommunicationMode('text')}
    aria-pressed={communicationMode === 'text'}
    aria-label="Modo texto"
    title="Modo texto"
  >
    <svg viewBox="0 0 24 24" aria-hidden="true">
      <path d="M4 5h16v11H8l-4 3V5Z" />
    </svg>
    <span>Texto</span>
  </button>

  <button
    type="button"
    className={`communication-switch__button ${
      communicationMode === 'voice' ? 'is-active' : ''
    }`}
    onClick={() => setCommunicationMode('voice')}
    aria-pressed={communicationMode === 'voice'}
    aria-label="Modo voz"
    title="Modo voz"
  >
    <svg viewBox="0 0 24 24" aria-hidden="true">
      <rect x="9" y="2" width="6" height="13" rx="3" />
      <path d="M5 10v2a7 7 0 0 0 14 0v-2" />
      <path d="M12 19v3M8 22h8" />
    </svg>
    <span>Voz</span>
  </button>

</div>

          <span className="app-status">
            <span className="app-status__dot" />
            Disponible
          </span>

          <button
            className="theme-toggle"
            type="button"
            onClick={toggleTheme}
            aria-label={
              theme === 'light'
                ? 'Activar modo oscuro'
                : 'Activar modo claro'
            }
            title={
              theme === 'light'
                ? 'Activar modo oscuro'
                : 'Activar modo claro'
            }
          >
            {theme === 'light' ? (
              <svg viewBox="0 0 24 24" aria-hidden="true">
                <path d="M21 12.8A9 9 0 1 1 11.2 3 7 7 0 0 0 21 12.8Z" />
              </svg>
            ) : (
              <svg viewBox="0 0 24 24" aria-hidden="true">
                <circle cx="12" cy="12" r="4" />
                <path d="M12 2v2 M12 20v2 M4.93 4.93l1.42 1.42 M17.65 17.65l1.42 1.42 M2 12h2 M20 12h2 M4.93 19.07l1.42-1.42 M17.65 6.35l1.42-1.42" />
              </svg>
            )}
          </button>

        </div>
      </header>

      {/* Main */}
      <main className="app-main">

        <section className="chat-container">

          <div className="welcome-section">

            <span className="welcome-section__eyebrow">
              INTELLIGENT DIGITAL CONSULTANT
            </span>

            <h1>
              ¿En qué puedo ayudarte
              <span> hoy?</span>
            </h1>

            <p className="welcome-section__description">
              Cuéntame qué necesitas para tu negocio.
              Analizaremos tus objetivos y encontraremos
              juntos la solución digital más adecuada.
            </p>

          </div>

         <div className="chat-messages">
  {messages.map((msg, index) => (
    <div
      key={index}
      className={`chat-message chat-message--${msg.role}`}
    >
      <div className="chat-message__content">
        {msg.content}
      </div>
    </div>
  ))}

  {isLoading && (
    <div className="chat-message chat-message--assistant">
      <div className="chat-message__content">
        <span className="typing-indicator">
  <span />
  <span />
  <span />
</span>
      </div>
    </div>
  )}

  <div ref={messagesEndRef} />
  
</div>

          <form
            className="chat-composer"
            onSubmit={(event) => {
            event.preventDefault();
            sendMessage();
           }}
          >

           
{communicationMode === 'text' ? (
  <>
    <textarea
      value={message}
      onChange={(event) => setMessage(event.target.value)}
      placeholder="Escribe tu mensaje..."
      rows={1}
      aria-label="Escribe tu mensaje"
    />

    <button
      className="composer-button"
      type="submit"
      disabled={!message.trim() || isLoading}
      aria-label="Enviar mensaje"
      title="Enviar mensaje"
    >
      <svg viewBox="0 0 24 24" aria-hidden="true">
        <path d="M22 2 11 13" />
        <path d="m22 2-7 20-4-9-9-4Z" />
      </svg>
    </button>
  </>
) : (
  <>
    <textarea
      value={message}
      onChange={(event) => setMessage(event.target.value)}
      placeholder={
        !speechSupported
          ? 'El reconocimiento de voz no está disponible en este navegador.'
          : voiceStatus === 'listening'
            ? 'Te estoy escuchando...'
            : 'Habla o revisa aquí tu transcripción...'
      }
      rows={1}
      aria-label="Transcripción del mensaje"
    />

    <button
      className={`voice-button ${
        voiceStatus === 'listening' ? 'is-listening' : ''
      }`}
      type="button"
      onClick={
        voiceStatus === 'listening'
          ? stopVoiceRecognition
          : startVoiceRecognition
      }
      disabled={!speechSupported || isLoading}
      aria-label={
        voiceStatus === 'listening'
          ? 'Detener grabación'
          : 'Iniciar grabación'
      }
      title={
        voiceStatus === 'listening'
          ? 'Detener grabación'
          : 'Iniciar grabación'
      }
    >
      <svg viewBox="0 0 24 24" aria-hidden="true">
        {voiceStatus === 'listening' ? (
          <rect x="7" y="7" width="10" height="10" />
        ) : (
          <>
            <rect x="9" y="2" width="6" height="13" rx="3" />
            <path d="M5 10v2a7 7 0 0 0 14 0v-2" />
            <path d="M12 19v3M8 22h8" />
          </>
        )}
      </svg>
    </button>

    <button
      className="composer-button"
      type="submit"
      disabled={!message.trim() || isLoading}
      aria-label="Enviar mensaje"
      title="Enviar mensaje"
    >
      <svg viewBox="0 0 24 24" aria-hidden="true">
        <path d="M22 2 11 13" />
        <path d="m22 2-7 20-4-9-9-4Z" />
      </svg>
    </button>
  </>
)}


            <button
              className="composer-button"
              type="submit"
              disabled={!message.trim() || isLoading}
              aria-label="Enviar mensaje"
              title="Enviar mensaje"
            >
              <svg viewBox="0 0 24 24" aria-hidden="true">
                <path d="M22 2 11 13" />
                <path d="m22 2-7 20-4-9-9-4Z" />
              </svg>
            </button>

          </form>

          <p className="composer-disclaimer">
            AI Consultant · Inteligencia artificial para tu negocio
          </p>

        </section>

      </main>
    </div>
  );
}

export default App;
