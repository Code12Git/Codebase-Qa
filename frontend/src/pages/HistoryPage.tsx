import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { getHistory, type HistoryItem } from "../api/chat";
import { getCodebaseFile } from "../api/document";
import type { Source } from "../api/chat";
import FileViewerModal from "../components/FileViewerModal";

function HistoryPage() {
  const [history, setHistory] = useState<HistoryItem[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [expanded, setExpanded] = useState<number | null>(null);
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

  useEffect(() => {
    let cancelled = false;
    (async () => {
      try {
        setLoading(true);
        setError(null);
        const data = await getHistory();
        if (!cancelled) setHistory(Array.isArray(data) ? data : []);
      } catch (err) {
        if (!cancelled) {
          setError(err instanceof Error ? err.message : "Failed to load history");
          setHistory([]);
        }
      } finally {
        if (!cancelled) setLoading(false);
      }
    })();
    return () => { cancelled = true; };
  }, []);

  return (
    <div className="min-h-[calc(100vh-4rem)] flex flex-col items-center px-6 py-16">
      <div className="max-w-2xl w-full">
        <Link
          to="/workspace"
          className="text-sm text-indigo-600 hover:text-indigo-700 mb-6 inline-flex items-center gap-1"
        >
          <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
            <polyline points="15 18 9 12 15 6" />
          </svg>
          Back to Workspace
        </Link>
        <h1 className="text-3xl font-bold text-slate-800 mb-2">Last 10 Q&As</h1>
        <p className="text-slate-500 mb-8">
          Your recent questions and answers from the codebase.
        </p>

        {loading ? (
          <div className="bg-white border border-slate-200 rounded-2xl p-8 text-center">
            <svg className="animate-spin mx-auto mb-3" width="28" height="28" viewBox="0 0 24 24" fill="none">
              <circle cx="12" cy="12" r="10" stroke="#e2e8f0" strokeWidth="3" />
              <path d="M12 2a10 10 0 0 1 10 10" stroke="#6366f1" strokeWidth="3" strokeLinecap="round" />
            </svg>
            <p className="text-slate-500 text-sm">Loading history...</p>
          </div>
        ) : error ? (
          <div className="bg-red-50 border border-red-200 rounded-2xl p-6">
            <p className="text-red-600 font-medium">Could not load history</p>
            <p className="text-red-500 text-sm mt-1">{error}</p>
          </div>
        ) : history.length === 0 ? (
          <div className="border-2 border-dashed border-slate-200 rounded-2xl p-12 text-center bg-slate-50">
            <p className="text-slate-500">No Q&As yet. Ask something in the Workspace to see them here.</p>
          </div>
        ) : (
          <ul className="space-y-4">
            {history.map((item, index) => (
              <li key={index} className="bg-white border border-slate-200 rounded-2xl overflow-hidden shadow-sm">
                <button
                  type="button"
                  className="w-full p-4 text-left flex items-center justify-between hover:bg-slate-50 transition-colors"
                  onClick={() => setExpanded(expanded === index ? null : index)}
                >
                  <span className="text-sm font-medium text-slate-800 line-clamp-1 pr-4">{item.question}</span>
                  <svg
                    width="18"
                    height="18"
                    viewBox="0 0 24 24"
                    fill="none"
                    stroke="currentColor"
                    strokeWidth="2"
                    className={`shrink-0 text-slate-400 transition-transform ${expanded === index ? "rotate-180" : ""}`}
                  >
                    <polyline points="6 9 12 15 18 9" />
                  </svg>
                </button>
                {expanded === index && (
                  <div className="border-t border-slate-200 p-4 space-y-4 bg-slate-50/50">
                    <div>
                      <p className="text-xs font-semibold text-slate-500 uppercase mb-1">Answer</p>
                      <p className="text-sm text-slate-700 whitespace-pre-wrap">{item.answer}</p>
                    </div>
                    {item.sources && item.sources.length > 0 && (
                      <div>
                        <p className="text-xs font-semibold text-slate-500 uppercase mb-2">Referenced files</p>
                        <ul className="space-y-2">
                          {item.sources.slice(0, 5).map((s, i) => (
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
                          {item.sources.length > 5 && (
                            <li className="text-xs text-slate-400">+{item.sources.length - 5} more</li>
                          )}
                        </ul>
                      </div>
                    )}
                    {item.snippets && item.snippets.length > 0 && (
                      <div>
                        <p className="text-xs font-semibold text-slate-500 uppercase mb-2">Snippets</p>
                        <ul className="space-y-2">
                          {item.snippets.slice(0, 2).map((snip, i) => (
                            <li key={i}>
                              <pre className="text-xs font-mono text-slate-600 bg-white p-2 rounded border border-slate-100 line-clamp-4 whitespace-pre-wrap">
                                {snip}
                              </pre>
                            </li>
                          ))}
                          {item.snippets.length > 2 && (
                            <li className="text-xs text-slate-400">+{item.snippets.length - 2} more</li>
                          )}
                        </ul>
                      </div>
                    )}
                  </div>
                )}
              </li>
            ))}
          </ul>
        )}
      </div>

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

export default HistoryPage;
