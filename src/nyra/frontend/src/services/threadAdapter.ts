import type { RemoteThreadListAdapter } from "@assistant-ui/react";
import { createAssistantStream } from "assistant-stream";

const API_URL = "http://localhost:8000";

async function request(url: string, options?: RequestInit) {
  const response = await fetch(`${API_URL}${url}`, {
    headers: {
      "Content-Type": "application/json",
    },
    ...options,
  });

  if (!response.ok) {
    throw new Error(`API error: ${response.status}`);
  }

  return response.json();
}

export const threadAdapter: RemoteThreadListAdapter = {

  async list() {
  const episodes = await request("/api/episodes");

  const threads = episodes.map((episode: any) => ({
    remoteId: episode.episode_id,
    title: episode.title,
    status: "regular" as const,
  }));

  console.log("Mapped threads:", threads);

  return { threads };
 },

  async initialize(localId, options) {
    // if localID exists, check if it exists on the backend, if not create a new episode

    const isEpisodeResponse = await fetch(
      "http://localhost:8000/api/is_episode",
      {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({ episode_id: localId }),
      }
    );

    const isEpisodeData = await isEpisodeResponse.json();
    if (!isEpisodeData.exists) {
        console.log("Episode doesn't exist - Creating episode..");
        const episode = await request("/api/start_new_episode", {
        method: "POST",
        body: JSON.stringify({
            episode_id: localId,
            custom: options?.custom,
        }),
        });
        return {
          remoteId: episode.episode_id,
        };
    }
    else {
        return {
      remoteId: localId,
    };
    }
  },

  async fetch(remoteId) {
    const episode = await request(`/api/episodes/${remoteId}`);

    return {
      remoteId: episode.episode_id,
      title: episode.title,
      status: episode.archived ? "archived" : "regular",
    };
  },

  async rename(remoteId, title) {
    // dummy implementation, as the backend does not support renaming yet
    console.log(`Renaming thread ${remoteId} to ${title}`);
  },

  async archive(remoteId) {
    // dummy implementation, as the backend does not support archiving yet
    console.log(`Archiving thread ${remoteId}`);
  },

  async unarchive(remoteId) {
    // dummy implementation, as the backend does not support unarchiving yet
    console.log(`Unarchiving thread ${remoteId}`);
  },

  async delete(remoteId) {
    // dummy implementation, as the backend does not support deleting yet
    console.log(`Deleting thread ${remoteId}`);
  },

  async generateTitle(remoteId, messages) {
    console.log(`Generating title for thread ${remoteId} with messages:`, messages);
    return createAssistantStream(async (controller) => {
      controller.appendText("New Conversation");
    });
  },
};