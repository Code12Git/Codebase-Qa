import { useState } from "react";
import DocumentUpload from "../components/DocumentUpload";
import DocumentList from "../components/DocumentList";
import QuestionBox from "../components/QuestionBox";
import AnswerCard from "../components/AnswerCard";
import FileViewerModal from "../components/FileViewerModal";
import {
  askQuestion,
  searchCodebase,
  getRefactorSuggestions,
  type ChatResponse,
  type Source,
  type RefactorResponse,
} from "../api/chat";
import { getCodebaseFile } from "../api/document";
import toast from "react-hot-toast";

function WorkspacePage() {
  const [refreshTrigger, setRefreshTrigger] = useState(0);
  const [chatData, setChatData] = useState<ChatResponse | null>(null);
  const [chatLoading, setChatLoading] = useState(false);
  const [chatError, setChatError] = useState<string | null>(null);

  const [searchQuery, setSearchQuery] = useState("");
  const [searchResults, setSearchResults] = useState<Source[] | null>(null);
  const [searchLoading, setSearchLoading] = useState(false);

  const [refactorQuery, setRefactorQuery] = useState("");
  const [refactorData, setRefactorData] = useState<RefactorResponse | null>(null);
  const [refactorLoading, setRefactorLoading] = useState(false);

  const [fileView, setFileView] = useState<{ path: string; content: string } | null>(null);
  const [openingPath, setOpeningPath] = useState<string | null>(null);

  const handleOpenFile = async (source: Source) => {
    if (!source.codebase_id || !source.file_path) return;
    const key = `${source.codebase_id}:${source.file_path}`;
    try {
      setOpeningPath(key);
      const res = await getCodebaseFile(source.codebase_id, source.file_path);
      setFileView({ path: res.path, content: res.content });
    } catch (err) {
      console.error(err);
    } finally {
      setOpeningPath(null);
    }
  };

  const handleUploadSuccess = () => setRefreshTrigger((prev) => prev + 1);

  const handleAsk = async (question: string) => {
    try {
      setChatLoading(true);
      setChatError(null);
      setChatData(null);
      const result = await askQuestion(question);
      setChatData(result);
    } catch (err) {
      const message = err instanceof Error ? err.message : "Failed to get answer";
      setChatError(message);
      toast.error(message);
    } finally {
      setChatLoading(false);
    }
  };

  const handleSearch = async () => {
    const q = searchQuery.trim();
    if (!q) return;
    try {
      setSearchLoading(true);
      setSearchResults(null);
      const results = await searchCodebase(q, 10);
      setSearchResults(results);
    } catch (err) {
      toast.error(err instanceof Error ? err.message : "Search failed");
      setSearchResults([]);
    } finally {
      setSearchLoading(false);
    }
  };

  const handleRefactor = async () => {
    const q = refactorQuery.trim();
    if (!q) return;
    try {
      setRefactorLoading(true);
      setRefactorData(null);
      const result = await getRefactorSuggestions(q);
      setRefactorData(result);
    } catch (err) {
      toast.error(err instanceof Error ? err.message : "Failed to get suggestions");
    } finally {
      setRefactorLoading(false);
    }
  };

  return (
    <div className="flex flex-1 flex-col lg:flex-row">
      <aside className="w-full lg:w-80 bg-white border-b lg:border-b-0 lg:border-r border-slate-200 lg:sticky lg:top-16 lg:h-[calc(100vh-4rem)] overflow-y-auto p-5 space-y-6 shrink-0">
        <DocumentUpload onUploadSuccess={handleUploadSuccess} />
        <DocumentList refreshTrigger={refreshTrigger} />
      </aside>

      <main className="flex-1 p-6 lg:p-10">
        <div className="max-w-3xl mx-auto space-y-8">
          <div>
            <h2 className="text-2xl lg:text-3xl font-bold text-slate-800">Ask your codebase</h2>
            <p className="text-slate-500 mt-1 mb-6">
              Ask questions and get answers with file paths, line ranges, and code snippets.
            </p>
            <QuestionBox onAsk={handleAsk} isLoading={chatLoading} />
            <AnswerCard data={chatData} isLoading={chatLoading} error={chatError} />
          </div>

          {/* Search */}
          <div className="bg-white border border-slate-200 rounded-2xl p-6 shadow-sm">
            <h3 className="text-sm font-semibold text-slate-700 mb-3">Search codebase</h3>
            <p className="text-xs text-slate-500 mb-3">Find matching files and snippets (no AI answer).</p>
            <div className="flex gap-2">
              <input
                type="text"
                placeholder="e.g. auth, retries"
                value={searchQuery}
                onChange={(e) => setSearchQuery(e.target.value)}
                onKeyDown={(e) => e.key === "Enter" && handleSearch()}
                className="flex-1 px-3 py-2 text-sm border border-slate-200 rounded-lg bg-slate-50 placeholder:text-slate-400 outline-none focus:border-indigo-500"
              />
              <button
                type="button"
                onClick={handleSearch}
                disabled={searchLoading || !searchQuery.trim()}
                className="px-4 py-2 text-sm font-medium text-white bg-indigo-600 hover:bg-indigo-700 disabled:opacity-50 rounded-lg"
              >
                {searchLoading ? "..." : "Search"}
              </button>
            </div>
            {searchResults !== null && (
              <div className="mt-4 space-y-2 max-h-60 overflow-y-auto">
                {searchResults.length === 0 ? (
                  <p className="text-sm text-slate-500">No matches.</p>
                ) : (
                  searchResults.map((s, i) => (
                    <div key={i} className="p-3 rounded-lg bg-slate-50 border border-slate-100 text-sm">
                      <div className="flex items-center justify-between gap-2 mb-1">
                        <p className="font-medium text-indigo-600 truncate min-w-0">{s.file_path}</p>
                        {s.codebase_id && (
                          <button
                            type="button"
                            onClick={() => handleOpenFile(s)}
                            disabled={openingPath !== null}
                            className="text-xs font-medium text-indigo-600 hover:text-indigo-700 hover:underline disabled:opacity-50 shrink-0"
                          >
                            {openingPath === `${s.codebase_id}:${s.file_path}` ? "..." : "Open file"}
                          </button>
                        )}
                      </div>
                      {(s.start_line != null || s.end_line != null) && (
                        <p className="text-xs text-slate-400">Lines {s.start_line ?? "?"}-{s.end_line ?? "?"}</p>
                      )}
                      <pre className="mt-1 text-slate-600 whitespace-pre-wrap line-clamp-3 font-mono text-xs">{s.snippet}</pre>
                    </div>
                  ))
                )}
              </div>
            )}
          </div>

          {/* Refactor suggestions */}
          <div className="bg-white border border-slate-200 rounded-2xl p-6 shadow-sm">
            <h3 className="text-sm font-semibold text-slate-700 mb-3">Refactor suggestions</h3>
            <p className="text-xs text-slate-500 mb-3">Describe an area (e.g. error handling) to get refactor ideas.</p>
            <div className="flex gap-2">
              <input
                type="text"
                placeholder="e.g. error handling in api layer"
                value={refactorQuery}
                onChange={(e) => setRefactorQuery(e.target.value)}
                onKeyDown={(e) => e.key === "Enter" && handleRefactor()}
                className="flex-1 px-3 py-2 text-sm border border-slate-200 rounded-lg bg-slate-50 placeholder:text-slate-400 outline-none focus:border-indigo-500"
              />
              <button
                type="button"
                onClick={handleRefactor}
                disabled={refactorLoading || !refactorQuery.trim()}
                className="px-4 py-2 text-sm font-medium text-white bg-slate-600 hover:bg-slate-700 disabled:opacity-50 rounded-lg"
              >
                {refactorLoading ? "..." : "Suggest"}
              </button>
            </div>
            {refactorData && (
              <div className="mt-4 space-y-3">
                <div className="p-4 rounded-lg bg-slate-50 border border-slate-100">
                  <p className="text-sm text-slate-700 whitespace-pre-wrap">{refactorData.suggestions}</p>
                </div>
                {refactorData.sources && refactorData.sources.length > 0 && (
                  <div className="space-y-2">
                    <p className="text-xs font-semibold text-slate-500 uppercase">Based on</p>
                    <ul className="space-y-1">
                      {refactorData.sources.map((s, i) => (
                        <li key={i} className="flex items-center justify-between gap-2">
                          <span className="text-xs text-indigo-600 truncate min-w-0">
                            {s.file_path}
                            {(s.start_line != null || s.end_line != null) && (
                              <span className="text-slate-400"> (Lines {s.start_line ?? "?"}-{s.end_line ?? "?"})</span>
                            )}
                          </span>
                          {s.codebase_id && (
                            <button
                              type="button"
                              onClick={() => handleOpenFile(s)}
                              disabled={openingPath !== null}
                              className="text-xs font-medium text-indigo-600 hover:text-indigo-700 hover:underline disabled:opacity-50 shrink-0"
                            >
                              {openingPath === `${s.codebase_id}:${s.file_path}` ? "..." : "Open file"}
                            </button>
                          )}
                        </li>
                      ))}
                    </ul>
                  </div>
                )}
              </div>
            )}
          </div>
        </div>
      </main>

      {fileView && (
        <FileViewerModal
          path={fileView.path}
          content={fileView.content}
          onClose={() => setFileView(null)}
        />
      )}
    </div>
  );
}

export default WorkspacePage;
