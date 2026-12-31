import { createAsyncThunk, createSlice } from "@reduxjs/toolkit";

interface AskResponse {
  answer: string;
  source_questions?: string[];
  source_question?: string;
}

interface Message {
  id: number;
  role: "user" | "assistant";
  text: string;
}

interface ChatState {
  query: string;
  messages: Message[];
  loading: boolean;
  error: string | null;
}

const initialState: ChatState = {
  query: "",
  messages: [],
  loading: false,
  error: null,
};

export const askQuestion = createAsyncThunk<
  AskResponse,
  { query: string; useGenAi: boolean }
>("chat/askQuestion", async ({ query, useGenAi }) => {
  const apiUrl = import.meta.env.VITE_API_URL || "http://127.0.0.1:8000";
  const response = await fetch(`${apiUrl}/api/ask`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ query, use_gen_ai: useGenAi }),
  });

  if (!response.ok) {
    const body = await response.json().catch(() => ({}));
    throw new Error(body.detail || "Unable to answer the question");
  }

  return response.json();
});

const chatSlice = createSlice({
  name: "chat",
  initialState,
  reducers: {
    setQuery(state, action: { payload: string }) {
      state.query = action.payload;
    },
  },
  extraReducers(builder) {
    builder
      .addCase(askQuestion.pending, (state, action) => {
        state.loading = true;
        state.error = null;
        state.messages.push({
          id: Date.now(),
          role: "user",
          text: action.meta.arg.query,
        });
      })
      .addCase(askQuestion.fulfilled, (state, action) => {
        state.loading = false;
        state.messages.push({
          id: Date.now() + 1,
          role: "assistant",
          text: action.payload.answer,
        });
      })
      .addCase(askQuestion.rejected, (state, action) => {
        state.loading = false;
        state.error = action.error.message || "Request failed";
        state.messages.push({
          id: Date.now() + 1,
          role: "assistant",
          text: action.error.message || "Request failed",
        });
      });
  },
});

export const { setQuery } = chatSlice.actions;
export default chatSlice.reducer;
