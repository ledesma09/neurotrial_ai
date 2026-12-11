import { useEffect, useRef, useState } from "react";
import CriteriaChart from "./components/CriteriaChart";
import QualityDistribution from "./components/QualityDistribution";
import SearchBar from "./components/SearchBar";
import StudiesTable from "./components/StudiesTable";
import SummaryCards from "./components/SummaryCards";
import { useAnalysis } from "./hooks/useAnalysis";
import DownloadCsvButton from "./components/DownloadCsvButton";

const API_BASE_URL = "http://127.0.0.1:8000";

const SAMPLE_ABSTRACT =
  "A randomized, double-blind, placebo-controlled trial evaluated levetiracetam in 180 adults with focal epilepsy over 12 weeks. Seizure frequency reduction at week 12 was the primary outcome, with significant reduction observed in the treatment group.";

const NORA_GREETING_VOICE =
  "Hola, soy Nora, tu Asistente de Auditoría Metodológica.";

function playNoraChime() {
  try {
    const AudioCtx = window.AudioContext || window.webkitAudioContext;
    if (!AudioCtx) return;

    const ctx = new AudioCtx();
    const now = ctx.currentTime;

    const osc = ctx.createOscillator();
    const gain = ctx.createGain();

    osc.type = "sine";
    osc.frequency.setValueAtTime(587.33, now); // D5
    osc.frequency.exponentialRampToValueAtTime(880, now + 0.14); // A5

    gain.gain.setValueAtTime(0.001, now);
    gain.gain.exponentialRampToValueAtTime(0.08, now + 0.03);
    gain.gain.exponentialRampToValueAtTime(0.0001, now + 0.28);

    osc.connect(gain);
    gain.connect(ctx.destination);

    osc.start(now);
    osc.stop(now + 0.3);

    osc.onended = () => ctx.close();
  } catch {
    // Si el navegador bloquea el audio automático, ignoramos sin error.
  }
}

function speakNoraPrompt() {
  try {
    if (!("speechSynthesis" in window)) return;
    window.speechSynthesis.cancel();

    const utterance = new SpeechSynthesisUtterance(NORA_GREETING_VOICE);
    utterance.lang = "es-ES";
    utterance.rate = 1.0;
    utterance.pitch = 1.06;
    utterance.volume = 0.88;

    const voices = window.speechSynthesis.getVoices();
    const spanishVoice = voices.find((v) =>
      v.lang.toLowerCase().startsWith("es")
    );
    if (spanishVoice) {
      utterance.voice = spanishVoice;
    }

    window.speechSynthesis.speak(utterance);
  } catch {
    // Ignorar si speechSynthesis no está disponible o bloqueado.
  }
}

function NoraLogo({ size = 28, bouncing = false }) {
  return (
    <svg
      className={`nora-logo-svg ${bouncing ? "is-bouncing" : ""}`}
      width={size}
      height={size}
      viewBox="0 0 36 36"
      fill="none"
      xmlns="http://www.w3.org/2000/svg"
      aria-hidden="true"
    >
      <defs>
        <linearGradient
          id="noraGrad"
          x1="4"
          y1="4"
          x2="32"
          y2="32"
          gradientUnits="userSpaceOnUse"
        >
          <stop offset="0%" stopColor="#0284C7" />
          <stop offset="55%" stopColor="#4F46E5" />
          <stop offset="100%" stopColor="#06B6D4" />
        </linearGradient>
      </defs>
      <rect
        x="2"
        y="2"
        width="32"
        height="32"
        rx="10"
        fill="url(#noraGrad)"
        fillOpacity="0.12"
        stroke="url(#noraGrad)"
        strokeWidth="1.5"
      />
      <circle cx="18" cy="18" r="5" fill="url(#noraGrad)" />
      <circle cx="10" cy="11" r="2.2" fill="#0284C7" />
      <circle cx="26" cy="11" r="2.2" fill="#4F46E5" />
      <circle cx="10" cy="25" r="2.2" fill="#06B6D4" />
      <circle cx="26" cy="25" r="2.2" fill="#0284C7" />
      <line
        x1="11.8"
        y1="12.6"
        x2="14.2"
        y2="14.8"
        stroke="url(#noraGrad)"
        strokeWidth="1.5"
        strokeLinecap="round"
      />
      <line
        x1="24.2"
        y1="12.6"
        x2="21.8"
        y2="14.8"
        stroke="url(#noraGrad)"
        strokeWidth="1.5"
        strokeLinecap="round"
      />
      <line
        x1="11.8"
        y1="23.4"
        x2="14.2"
        y2="21.2"
        stroke="url(#noraGrad)"
        strokeWidth="1.5"
        strokeLinecap="round"
      />
      <line
        x1="24.2"
        y1="23.4"
        x2="21.8"
        y2="21.2"
        stroke="url(#noraGrad)"
        strokeWidth="1.5"
        strokeLinecap="round"
      />
    </svg>
  );
}

function App() {
  const { status, data, error, search } = useAnalysis();

  const [mode, setMode] = useState("clinicaltrials"); // "clinicaltrials" | "ai"
  const [abstractText, setAbstractText] = useState(SAMPLE_ABSTRACT);
  const [conditionLabel, setConditionLabel] = useState("Epilepsy");
  const [uploadedFileName, setUploadedFileName] = useState("");
  const [aiStatus, setAiStatus] = useState("idle"); // "idle" | "loading" | "success" | "error"
  const [aiData, setAiData] = useState(null);
  const [aiError, setAiError] = useState("");

  // Se ejecuta una sola vez al entrar a la pestaña de Nora
  const hasTriggeredNoraIntro = useRef(false);
  const [logoBouncing, setLogoBouncing] = useState(false);
  const [showAttentionTag, setShowAttentionTag] = useState(false);

  // Estado del chat con Nora
  const [chatInput, setChatInput] = useState("");
  const [chatLoading, setChatLoading] = useState(false);
  const [chatMessages, setChatMessages] = useState([
    {
      role: "assistant",
      content:
        "¡Hola! Soy Nora, tu Asistente de Auditoría Metodológica. Pega un abstract, sube un archivo o pregúntame sobre el diseño del estudio.",
    },
  ]);

  useEffect(() => {
    if (mode !== "ai" || hasTriggeredNoraIntro.current) return;
    hasTriggeredNoraIntro.current = true;

    setLogoBouncing(true);
    setShowAttentionTag(true);
    playNoraChime();
    speakNoraPrompt();

    const bounceTimer = setTimeout(() => setLogoBouncing(false), 950);
    const tagTimer = setTimeout(() => setShowAttentionTag(false), 4000);

    return () => {
      clearTimeout(bounceTimer);
      clearTimeout(tagTimer);
    };
  }, [mode]);

  function handleFileUpload(e) {
    const file = e.target.files?.[0];
    if (!file) return;

    const reader = new FileReader();
    reader.onload = (event) => {
      const content = String(event.target?.result || "").trim();
      if (content) {
        setAbstractText(content);
        setUploadedFileName(file.name);
        setAiError("");
      }
    };
    reader.readAsText(file);
  }

  async function handleAiAnalyze(e) {
    e.preventDefault();
    const cleaned = abstractText.trim();
    if (!cleaned) {
      setAiError("Pega un abstract o sube un archivo de texto antes de evaluar.");
      setAiStatus("error");
      return;
    }

    setAiStatus("loading");
    setAiError("");

    try {
      const response = await fetch(`${API_BASE_URL}/api/ai-extract`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          texts: [cleaned],
          condition: conditionLabel.trim() || "Epilepsy (Nora AI)",
        }),
      });

      const payload = await response.json();
      if (!response.ok) {
        throw new Error(
          payload.detail || "No se pudo completar la extracción con Nora."
        );
      }

      setAiData(payload);
      setAiStatus("success");
    } catch (err) {
      setAiError(err.message || "Error de conexión con la API.");
      setAiStatus("error");
    }
  }

  async function handleSendChat(e) {
    e.preventDefault();
    const msg = chatInput.trim();
    if (!msg || chatLoading) return;

    const nextMessages = [...chatMessages, { role: "user", content: msg }];
    setChatMessages(nextMessages);
    setChatInput("");
    setChatLoading(true);

    try {
      const response = await fetch(`${API_BASE_URL}/api/ai-chat`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          message: msg,
          context_text: abstractText,
          history: nextMessages.slice(-6),
        }),
      });

      const payload = await response.json();
      if (!response.ok) {
        throw new Error(payload.detail || "Nora no pudo responder.");
      }

      setChatMessages([
        ...nextMessages,
        { role: "assistant", content: payload.reply },
      ]);
    } catch (err) {
      setChatMessages([
        ...nextMessages,
        {
          role: "assistant",
          content: `Hubo un inconveniente al consultar con Nora: ${err.message}`,
        },
      ]);
    } finally {
      setChatLoading(false);
    }
  }

  const activeStatus = mode === "clinicaltrials" ? status : aiStatus;
  const activeData = mode === "clinicaltrials" ? data : aiData;
  const activeError = mode === "clinicaltrials" ? error : aiError;

  return (
    <main className={`app-shell ${mode === "ai" ? "theme-nora-light" : ""}`}>
      <header className="app-header">
        <h1>Calidad metodológica de ensayos clínicos</h1>

        <div className="mode-switch" role="tablist" aria-label="Modo de análisis">
          <button
            type="button"
            role="tab"
            aria-selected={mode === "clinicaltrials"}
            className={`mode-tab ${mode === "clinicaltrials" ? "is-active" : ""}`}
            onClick={() => setMode("clinicaltrials")}
          >
            ClinicalTrials.gov
          </button>
          <button
            type="button"
            role="tab"
            aria-selected={mode === "ai"}
            className={`mode-tab ${mode === "ai" ? "is-active" : ""}`}
            onClick={() => setMode("ai")}
          >
            Nora · IA Clínica
          </button>
        </div>
      </header>

      {mode === "clinicaltrials" ? (
        <SearchBar onSearch={search} isLoading={status === "loading"} />
      ) : (
        <section
          className="nora-workspace"
          aria-label="Espacio de trabajo con Nora"
        >
          <div className="nora-welcome-banner">
            <NoraLogo size={32} bouncing={logoBouncing} />
            <div>
              <strong>Nora · Asistente de Auditoría Metodológica:</strong>
              <span>
                {" "}
                ¡Hola! Soy Nora. Pega un abstract o sube un archivo (.txt, .md,
                .csv) para auditar su calidad metodológica o escríbeme abajo para
                analizarlo juntas.
              </span>
            </div>
          </div>

          <form onSubmit={handleAiAnalyze} className="ai-extractor-form">
            <div className="ai-form-row">
              <div className="ai-field">
                <label htmlFor="ai-condition">Condición o etiqueta</label>
                <input
                  id="ai-condition"
                  type="text"
                  value={conditionLabel}
                  onChange={(e) => setConditionLabel(e.target.value)}
                  placeholder="Ej. Focal Epilepsy"
                />
              </div>

              <div className="ai-field">
                <label htmlFor="ai-file">
                  Subir archivo de abstract (.txt, .md, .csv)
                </label>
                <input
                  id="ai-file"
                  type="file"
                  accept=".txt,.md,.csv,.json"
                  onChange={handleFileUpload}
                />
                {uploadedFileName && (
                  <small className="file-badge">
                    Archivo cargado: {uploadedFileName}
                  </small>
                )}
              </div>
            </div>

            <div className="ai-field">
              <label htmlFor="ai-abstract">
                Abstract o texto del estudio clínico
              </label>
              <textarea
                id="ai-abstract"
                rows={6}
                value={abstractText}
                onChange={(e) => setAbstractText(e.target.value)}
                placeholder="Pega aquí el abstract o resumen metodológico del estudio..."
              />
            </div>

            <div className="ai-actions">
              <button type="submit" disabled={aiStatus === "loading"}>
                {aiStatus === "loading"
                  ? "Nora está analizando..."
                  : "Auditar abstract con Nora"}
              </button>
              <button
                type="button"
                className="secondary-btn"
                onClick={() => {
                  setAbstractText("");
                  setUploadedFileName("");
                }}
              >
                Limpiar texto
              </button>
            </div>
          </form>

          <div className="nora-chat-box">
            <div className="nora-chat-header">
              <NoraLogo size={28} bouncing={logoBouncing} />
              <h3 className="nora-chat-title">Conversar con Nora</h3>
              {showAttentionTag && (
                <span className="nora-call-pill">
                  Hola, soy Nora, tu Asistente de Auditoría Metodológica.
                </span>
              )}
            </div>

            <div className="nora-chat-messages">
              {chatMessages.map((m, idx) => (
                <div
                  key={idx}
                  className={`chat-bubble ${
                    m.role === "user" ? "from-user" : "from-nora"
                  }`}
                >
                  <strong>{m.role === "user" ? "Tú" : "Nora"}:</strong>{" "}
                  {m.content}
                </div>
              ))}
              {chatLoading && (
                <div className="chat-bubble from-nora">
                  <strong>Nora:</strong> Pensando…
                </div>
              )}
            </div>

            <form onSubmit={handleSendChat} className="nora-chat-form">
              <input
                type="text"
                value={chatInput}
                onChange={(e) => setChatInput(e.target.value)}
                placeholder="Pregúntale a Nora sobre cegamiento, aleatorización, tamaño muestral o sesgos..."
              />
              <button type="submit" disabled={chatLoading}>
                Enviar
              </button>
            </form>
          </div>
        </section>
      )}

      {activeStatus === "idle" && (
        <p className="status">
          {mode === "clinicaltrials"
            ? "Escribe una condición o elige una sugerencia para comenzar."
            : "Listo: haz clic en «Auditar abstract con Nora» o pregúntale directamente en el chat."}
        </p>
      )}

      {activeStatus === "loading" && (
        <p className="status" role="status">
          <span className="spinner" aria-hidden="true" />
          {mode === "clinicaltrials"
            ? "Consultando ClinicalTrials.gov…"
            : "Nora está extrayendo variables clínicas y calculando el puntaje…"}
        </p>
      )}

      {activeStatus === "error" && (
        <p className="alert" role="alert">
          {activeError}
        </p>
      )}

      {activeStatus === "success" && activeData && (
        <>
          <div className="results-header">
            <h2 className="results-title">
              Resultados para «{activeData.condition}»
            </h2>
            <DownloadCsvButton
              studies={activeData.studies}
              condition={activeData.condition}
            />
          </div>

          {mode === "ai" && activeData.studies?.[0]?.evidence_quote && (
            <blockquote className="ai-evidence">
              <strong>Evidencia extraída por Nora:</strong> «
              {activeData.studies[0].evidence_quote}»
            </blockquote>
          )}

          <SummaryCards summary={activeData.summary} />
          <div className="charts">
            <QualityDistribution summary={activeData.summary} />
            <CriteriaChart summary={activeData.summary} />
          </div>
          <StudiesTable
            studies={activeData.studies}
            minSampleSize={activeData.summary?.min_sample_size ?? 100}
          />
        </>
      )}

      <footer className="app-footer">
        Fuente: ClinicalTrials.gov (API v2) y auditoría asistida por Nora (IA).
        Es una aproximación metodológica; no equivale a una evaluación CONSORT
        completa.
      </footer>
    </main>
  );
}

export default App;