import axios from "axios";
import { fileUploadInstance, publicInstance } from "../helpers/axiosInstance";


const uploadDocument = async (file: File) => {
  const formData = new FormData();
  formData.append("file", file);
  try {
    const response = await fileUploadInstance.post("/documents/upload", formData);
    return response.data;
  } catch (error: unknown) {
    if (axios.isAxiosError(error)) {
      const detail = error.response?.data?.detail;
      const message =
        typeof detail === "string" ? detail : detail?.message || "Error uploading";
      throw new Error(message);
    }
    throw new Error("Something went wrong. Please try again.");
  }
};

const getDocuments = async () => {
  try {
    const response = await publicInstance.get("/documents/");
    const result = response.data;
    if (!result?.success) throw new Error(result?.message || "Failed to fetch documents");
    return result.data;
  } catch (error: unknown) {
    if (axios.isAxiosError(error)) {
      const detail = error.response?.data?.detail;
      const message =
        typeof detail === "string" ? detail : detail?.message || "Error fetching documents";
      throw new Error(message);
    }
    throw error instanceof Error ? error : new Error("Something went wrong.");
  }
};

const getDocumentContent = async (filename: string) => {
  try {
    const response = await publicInstance.get(`/documents/${encodeURIComponent(filename)}`);
    const result = response.data;
    if (!result?.success) throw new Error(result?.message || "Failed to fetch content");
    return result.data;
  } catch (error: unknown) {
    if (axios.isAxiosError(error)) {
      const detail = error.response?.data?.detail;
      const message =
        typeof detail === "string" ? detail : detail?.message || "Error fetching content";
      throw new Error(message);
    }
    throw error instanceof Error ? error : new Error("Something went wrong.");
  }
};


export interface CodebaseItem {
  codebase_id: string;
  path: string;
}

const uploadCodebaseZip = async (file: File) => {
  const formData = new FormData();
  formData.append("file", file);
  try {
    const response = await fileUploadInstance.post("/documents/codebases/upload-zip", formData);
    const result = response.data;
    if (!result?.success) throw new Error(result?.message || "Upload failed");
    return result.data;
  } catch (error: unknown) {
    if (axios.isAxiosError(error)) {
      const detail = error.response?.data?.detail;
      const message =
        typeof detail === "string" ? detail : detail?.message || "Upload failed";
      throw new Error(message);
    }
    throw new Error("Something went wrong. Please try again.");
  }
};

const connectGitHub = async (repoUrl: string) => {
  try {
    const response = await publicInstance.post("/documents/codebases/connect-github", {
      repo_url: repoUrl.trim(),
    });
    const result = response.data;
    if (!result?.success) throw new Error(result?.message || "Connect failed");
    return result.data;
  } catch (error: unknown) {
    if (axios.isAxiosError(error)) {
      const detail = error.response?.data?.detail;
      const message =
        typeof detail === "string" ? detail : detail?.message || "Connect failed";
      throw new Error(message);
    }
    throw new Error("Something went wrong. Please try again.");
  }
};

const listCodebases = async (): Promise<CodebaseItem[]> => {
  try {
    const response = await publicInstance.get("/documents/codebases");
    const result = response.data;
    if (!result?.success) throw new Error(result?.message || "Failed to list codebases");
    return result.data ?? [];
  } catch (error: unknown) {
    if (axios.isAxiosError(error)) {
      const detail = error.response?.data?.detail;
      const message =
        typeof detail === "string" ? detail : detail?.message || "Failed to list codebases";
      throw new Error(message);
    }
    throw error instanceof Error ? error : new Error("Something went wrong.");
  }
};

const getCodebaseFile = async (codebaseId: string, relativePath: string) => {
  try {
    const response = await publicInstance.get(
      `/documents/codebases/${encodeURIComponent(codebaseId)}/file`,
      { params: { path: relativePath } }
    );
    const result = response.data;
    if (!result?.success) throw new Error(result?.message || "Failed to load file");
    return result.data as { codebase_id: string; path: string; content: string };
  } catch (error: unknown) {
    if (axios.isAxiosError(error)) {
      const detail = error.response?.data?.detail;
      const message =
        typeof detail === "string" ? detail : detail?.message || "Failed to load file";
      throw new Error(message);
    }
    throw error instanceof Error ? error : new Error("Something went wrong.");
  }
};

export {
  uploadDocument,
  getDocuments,
  getDocumentContent,
  uploadCodebaseZip,
  connectGitHub,
  listCodebases,
  getCodebaseFile,
};
