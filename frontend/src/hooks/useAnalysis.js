import { useCallback, useRef, useState } from "react";
import { fetchAnalysis } from "../api/analysisApi";

/**
 * Maneja el ciclo de vida de una búsqueda: idle -> loading -> success | error.
 *
 * Guardar un único "status" evita estados imposibles (por ejemplo, estar
 * "cargando" y "con error" a la vez).
 *
 * @returns {{status: string, data: object|null, error: string|null,
 *            search: (condition: string) => Promise<void>}}
 */
export function useAnalysis() {
  const [state, setState] = useState({ status: "idle", data: null, error: null });
  // Guardamos el controlador de la petición en curso para poder cancelarla.
  const controllerRef = useRef(null);

  const search = useCallback(async (condition) => {
    // Si el usuario busca de nuevo, cancelamos la petición anterior para que
    // una respuesta vieja no pise a la nueva.
    controllerRef.current?.abort();
    const controller = new AbortController();
    controllerRef.current = controller;

    setState({ status: "loading", data: null, error: null });

    try {
      const data = await fetchAnalysis(condition, { signal: controller.signal });
      setState({ status: "success", data, error: null });
    } catch (error) {
      if (error.name === "AbortError") return; // cancelación intencional
      // fetch lanza TypeError cuando no logra conectar con el servidor.
      const message =
        error instanceof TypeError
          ? "No se pudo conectar con el servidor. ¿Está corriendo uvicorn?"
          : error.message;
      setState({ status: "error", data: null, error: message });
    }
  }, []);

  return { ...state, search };
}