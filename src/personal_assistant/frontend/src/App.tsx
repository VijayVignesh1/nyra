import {
  AssistantRuntimeProvider,
  useLocalRuntime,
} from "@assistant-ui/react";

import { Thread } from
  "./components/assistant-ui/elements/thread.aui";

import { backendAdapter } from "./backend-adapter";

function App() {
  const runtime = useLocalRuntime(backendAdapter);

  return (
    <AssistantRuntimeProvider runtime={runtime}>
      <main className="h-dvh">
        <Thread />
      </main>
    </AssistantRuntimeProvider>
  );
}

export default App;