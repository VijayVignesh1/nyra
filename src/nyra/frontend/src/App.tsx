import {
  AssistantRuntimeProvider,
  useLocalRuntime,
  AuiConfig,
  Suggestions,
} from "@assistant-ui/react";

import { Thread } from
  "./components/assistant-ui/elements/thread.aui";

import { backendAdapter } from "./backend-adapter";

import { useBackendReady } from "./hooks/use-backend-ready";
import { ModelLoadingView } from "@/components/assistant-ui/elements/model-loading-view";


function App() {
  const backendReady = useBackendReady();
  const runtime = useLocalRuntime(backendAdapter);

  const config = AuiConfig({
      suggestions: Suggestions([
        {
          title: "Recall my memories",
          label: "Find something I wrote",
          prompt: "Search my diary for my recent experiences.",
          custom: { icon: "BookOpen" },
        },
        {
          title: "Summarize my week",
          label: "Review my recent activities",
          prompt: "Summarize my recent week.",
          custom: { icon: "CalendarDays" },
        },
        {
          title: "India cricket updates",
          label: "Check scores, results, and upcoming matches",
          prompt: "Give me the latest India cricket scores, match results, and upcoming fixtures.",
          custom: { icon: "Trophy" },
        },
        {
          title: "Important dates this week",
          label: "Birthdays, anniversaries, and special occasions",
          prompt: "Look through my diary and memories for important dates this week, including friends' birthdays, wedding anniversaries, and other special occasions. Tell me whose occasion it is and the date.",
          custom: { icon: "CalendarHeart" },
        },
      ]),
    });
    
  return (
    <AssistantRuntimeProvider runtime={runtime} config={config}>
      <main className="h-dvh">
        {!backendReady ? <ModelLoadingView /> : <Thread />}
      </main>
    </AssistantRuntimeProvider>
  );
}

export default App;