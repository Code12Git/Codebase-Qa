import { useEffect, useState, useCallback } from "react";
import { listCodebases, type CodebaseItem } from "../api/document";

interface DocumentListProps {
  refreshTrigger: number;
}

function DocumentList({ refreshTrigger }: DocumentListProps) {
  const [codebases, setCodebases] = useState<CodebaseItem[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const fetchCodebases = useCallback(async () => {
    try {
      setLoading(true);
      setError(null);
      const data = await listCodebases();
      setCodebases(Array.isArray(data) ? data : []);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to load codebases");
      setCodebases([]);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    fetchCodebases();
  }, [fetchCodebases, refreshTrigger]);

  return (
    <div>
      <h3 className="text-xs font-semibold uppercase tracking-wider text-slate-400 mb-3">
        Codebases ({codebases.length})
      </h3>
      {loading ? (
        <p className="text-sm text-slate-400 text-center py-6">Loading codebases...</p>
      ) : error ? (
        <p className="text-sm text-red-400 text-center py-6">{error}</p>
      ) : codebases.length === 0 ? (
        <p className="text-sm text-slate-400 text-center py-6">
          No codebases yet. Upload a zip or connect a repo to begin.
        </p>
      ) : (
        <ul className="space-y-2">
          {codebases.map((cb) => (
            <li
              key={cb.codebase_id}
              className="flex items-center p-2 rounded-lg bg-slate-50 hover:bg-slate-100 transition-colors"
            >
              <div className="min-w-0 flex-1">
                <p className="text-sm font-medium text-slate-700 truncate" title={cb.path}>
                  {cb.path || cb.codebase_id}
                </p>
                <p className="text-xs text-slate-400 font-mono truncate">{cb.codebase_id}</p>
              </div>
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}

export default DocumentList;
