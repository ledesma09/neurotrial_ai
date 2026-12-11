import { useState } from "react";

// Atajos para probar rápido. ClinicalTrials.gov funciona mejor en inglés.
const SUGGESTIONS = ["epilepsy", "hypertension", "migraine", "diabetes"];
const MIN_LENGTH = 2; // igual que min_length en el backend

/**
 * Barra de búsqueda de condiciones médicas.
 *
 * @param {{onSearch: (condition: string) => void, isLoading: boolean}} props
 */
function SearchBar({ onSearch, isLoading }) {
  // Input "controlado": React es la fuente de verdad del texto escrito.
  const [text, setText] = useState("");

  const submit = (condition) => {
    const trimmed = condition.trim();
    if (trimmed.length >= MIN_LENGTH) onSearch(trimmed);
  };

  const handleSubmit = (event) => {
    event.preventDefault(); // evita que el formulario recargue la página
    submit(text);
  };

  const handleSuggestion = (suggestion) => {
    setText(suggestion);
    submit(suggestion);
  };

  return (
    <form className="search" onSubmit={handleSubmit} role="search">
      <label className="search-label" htmlFor="condition">
        Condición médica (en inglés)
      </label>

      <div className="search-field">
        <input
          id="condition"
          type="search"
          value={text}
          onChange={(event) => setText(event.target.value)}
          placeholder='Ej. "epilepsy"'
          maxLength={80}
        />
        <button
          type="submit"
          className="button-primary"
          disabled={isLoading || text.trim().length < MIN_LENGTH}
        >
          {isLoading ? "Buscando…" : "Buscar"}
        </button>
      </div>

      <div className="suggestions">
        <span>Prueba con:</span>
        {SUGGESTIONS.map((suggestion) => (
          <button
            key={suggestion}
            type="button"
            className="chip"
            disabled={isLoading}
            onClick={() => handleSuggestion(suggestion)}
          >
            {suggestion}
          </button>
        ))}
      </div>
    </form>
  );
}

export default SearchBar;