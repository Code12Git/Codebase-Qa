import axios from "axios";
import { publicInstance } from "../helpers/axiosInstance";

export interface Source {
  file_path: string;
  start_line?: number;
  end_line?: number;
  snippet: string;
  codebase_id?: string;
  score?: number;
}

export interface ChatResponse {
  answer: string;
  sources: Source[];
  snippets?: string[];
}

export interface HistoryItem {
  question: string;
  answer: string;
  sources: Source[];
  snippets: string[];
}

const askQuestion = async (question: string): Promise<ChatResponse> => {
  try {
    const response = await publicInstance.post("/chat/ask", { question });
    const result = response.data;
    if (!result?.success) throw new Error(result?.message || "Failed to get answer");
    return result.data;
  } catch (error: unknown) {
    if (axios.isAxiosError(error)) {
      const detail = error.response?.data?.detail;
      const message =
        typeof detail === "string" ? detail : detail?.message || "Error getting answer";
      throw new Error(message);
    }
    throw error instanceof Error ? error : new Error("Something went wrong. Please try again.");
  }
};

const getHistory = async (): Promise<HistoryItem[]> => {
  try {
    const response = await publicInstance.get("/chat/history");
    const result = response.data;
    if (!result?.success) throw new Error(result?.message || "Failed to load history");
    return (result.data ?? []) as HistoryItem[];
  } catch (error: unknown) {
    if (axios.isAxiosError(error)) {
      const detail = error.response?.data?.detail;
      const message =
        typeof detail === "string" ? detail : detail?.message || "Failed to load history";
      throw new Error(message);
    }
    throw error instanceof Error ? error : new Error("Something went wrong.");
  }
};

const searchCodebase = async (query: string, k: number = 10): Promise<Source[]> => {
  try {
    const response = await publicInstance.get("/chat/search", { params: { q: query, k } });
    const result = response.data;
    if (!result?.success) throw new Error(result?.message || "Search failed");
    return (result.data?.results ?? []) as Source[];
  } catch (error: unknown) {
    if (axios.isAxiosError(error)) {
      const detail = error.response?.data?.detail;
      const message =
        typeof detail === "string" ? detail : detail?.message || "Search failed";
      throw new Error(message);
    }
    throw error instanceof Error ? error : new Error("Something went wrong.");
  }
};

export interface RefactorResponse {
  suggestions: string;
  sources: Source[];
}

const getRefactorSuggestions = async (question: string): Promise<RefactorResponse> => {
  try {
    const response = await publicInstance.post("/chat/refactor-suggestions", { question });
    const result = response.data;
    if (!result?.success) throw new Error(result?.message || "Failed to get suggestions");
    return result.data;
  } catch (error: unknown) {
    if (axios.isAxiosError(error)) {
      const detail = error.response?.data?.detail;
      const message =
        typeof detail === "string" ? detail : detail?.message || "Failed to get suggestions";
      throw new Error(message);
    }
    throw error instanceof Error ? error : new Error("Something went wrong.");
  }
};

export { askQuestion, getHistory, searchCodebase, getRefactorSuggestions };
