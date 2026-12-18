import type {
  ChatModelAdapter,
} from "@assistant-ui/react";

export const backendAdapter: ChatModelAdapter = {

  async *run({ messages, abortSignal, unstable_threadId }) {

    const isEpisodeResponse = await fetch(
      "http://localhost:8000/api/is_episode",
      {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({ episode_id: unstable_threadId }),
        signal: abortSignal,
      }
    );
    const isEpisodeData = await isEpisodeResponse.json();
    if (!isEpisodeData.exists) {

        console.log("Episode doesn't exist - Creating episode..");
        const createEpisodeResponse = await fetch(
        "http://localhost:8000/api/start_new_episode",
        {
            method: "POST",
            headers: {
            "Content-Type": "application/json",
            },
            body: JSON.stringify({ episode_id: unstable_threadId }),
            signal: abortSignal,
        }
        );
        const createEpisodeData = await createEpisodeResponse.json();
        if (!createEpisodeData.exists) {
          throw new Error("Failed to create episode");
        }
    }

    else {
        console.log("Episode exists. Using existing episode...");
    }

    // Get the latest user message
    const lastMessage = [...messages]
      .reverse()
      .find((m) => m.role === "user");

    if (!lastMessage) {
      throw new Error("No user message found");
    }

    const content = lastMessage.content
      .filter((part) => part.type === "text")
      .map((part) => part.text)
      .join("");

    const response = await fetch(
      "http://localhost:8000/api/chat",
      {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({ content, episode_id: unstable_threadId }),
        signal: abortSignal,
      }
    );

    if (!response.ok || !response.body) {
      throw new Error("Backend request failed");
    }

    const reader = response.body
      .pipeThrough(new TextDecoderStream())
      .getReader();

    let text = "";

    while (true) {
      const { done, value } = await reader.read();

      if (done) break;

      text += value;

      // Yield the complete accumulated response
      yield {
        content: [
          {
            type: "text",
            text,
          },
        ],
      };
    }

    // Close the episode after the chat is done
    await fetch(
      "http://localhost:8000/api/close_episode",
      {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({ episode_id: unstable_threadId }),
        signal: abortSignal,
      }
    );
    if (response.ok) {
      console.log("Episode closed successfully");
    } else {
      console.error("Failed to close episode");
    }
  },
};