import { useEffect, useState } from "react";

export function useBackendReady() {
  const [ready, setReady] = useState(false);

  useEffect(() => {
    let cancelled = false;

    async function checkBackend() {
      while (!cancelled) {
        try {
          const response = await fetch(
            "http://localhost:8000/health"
          );

          if (response.ok) {
            const data = await response.json();

            if (data.status === "ready") {
              setReady(true);
              return;
            }
          }
        } catch (error) {
          // Backend is not available yet
        }

        await new Promise(resolve => setTimeout(resolve, 2000));
      }
    }

    checkBackend();

    return () => {
      cancelled = true;
    };
  }, []);

  return ready;
}