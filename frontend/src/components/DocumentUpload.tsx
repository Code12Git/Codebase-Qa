import { useRef, useState } from "react";
import { uploadCodebaseZip, connectGitHub } from "../api/document";
import { toast } from "react-hot-toast";

interface DocumentUploadProps {
  onUploadSuccess: () => void;
}

function DocumentUpload({ onUploadSuccess }: DocumentUploadProps) {
  const inputRef = useRef<HTMLInputElement>(null);
  const [dragging, setDragging] = useState(false);
  const [githubUrl, setGithubUrl] = useState("");
  const [githubLoading, setGithubLoading] = useState(false);

  const isZip = (file: File) => file.name.toLowerCase().endsWith(".zip");

  const handleZipUpload = async (file: File) => {
    if (!isZip(file)) {
      toast.error("Only .zip files are accepted.");
      return;
    }
    try {
      const res = await uploadCodebaseZip(file);
      toast.success(res?.message ?? "Zip uploaded. Indexing in background.");
      onUploadSuccess();
    } catch (err) {
      toast.error(err instanceof Error ? err.message : "Upload failed");
    } finally {
      if (inputRef.current) inputRef.current.value = "";
    }
  };

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target?.files?.[0];
    if (file) handleZipUpload(file);
  };

  const handleDrop = (e: React.DragEvent) => {
    e.preventDefault();
    setDragging(false);
    const file = e.dataTransfer.files?.[0];
    if (file) handleZipUpload(file);
  };

  const handleConnectGitHub = async () => {
    const url = githubUrl.trim();
    if (!url) {
      toast.error("Enter a GitHub repo URL");
      return;
    }
    if (!url.toLowerCase().includes("github.com")) {
      toast.error("Enter a valid GitHub URL (e.g. https://github.com/owner/repo)");
      return;
    }
    try {
      setGithubLoading(true);
      const res = await connectGitHub(url);
      toast.success(res?.message ?? "Repo cloned. Indexing in background.");
      setGithubUrl("");
      onUploadSuccess();
    } catch (err) {
      toast.error(err instanceof Error ? err.message : "Connect failed");
    } finally {
      setGithubLoading(false);
    }
  };

  return (
    <div className="space-y-4">
      <div>
        <h3 className="text-xs font-semibold uppercase tracking-wider text-slate-400 mb-3">
          Upload codebase (zip)
        </h3>
        <div
          className={`border-2 border-dashed rounded-xl p-6 text-center cursor-pointer transition-colors ${
            dragging
              ? "border-indigo-500 bg-indigo-50"
              : "border-slate-200 bg-slate-50 hover:border-indigo-400 hover:bg-indigo-50/50"
          }`}
          onClick={() => inputRef.current?.click()}
          onDragOver={(e) => { e.preventDefault(); setDragging(true); }}
          onDragLeave={(e) => { e.preventDefault(); setDragging(false); }}
          onDrop={handleDrop}
        >
          <input
            ref={inputRef}
            onChange={handleFileChange}
            type="file"
            accept=".zip,application/zip"
            hidden
          />
          <svg className="mx-auto mb-3" width="36" height="36" viewBox="0 0 36 36" fill="none">
            <path d="M18 6v18M12 14l6-6 6 6" stroke="#6366f1" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" />
            <path d="M30 24v4a2 2 0 01-2 2H8a2 2 0 01-2-2v-4" stroke="#6366f1" strokeWidth="2" strokeLinecap="round" />
          </svg>
          <p className="text-sm text-slate-500">
            <span className="text-indigo-600 font-medium">Click to upload</span> or drag & drop
          </p>
          <p className="text-xs text-slate-400 mt-1">.zip only</p>
        </div>
      </div>

      <div>
        <h3 className="text-xs font-semibold uppercase tracking-wider text-slate-400 mb-3">
          Connect GitHub repo
        </h3>
        <div className="flex gap-2">
          <input
            type="url"
            placeholder="https://github.com/owner/repo"
            value={githubUrl}
            onChange={(e) => setGithubUrl(e.target.value)}
            onKeyDown={(e) => e.key === "Enter" && handleConnectGitHub()}
            className="flex-1 px-3 py-2 text-sm border border-slate-200 rounded-lg bg-slate-50 placeholder:text-slate-400 outline-none focus:border-indigo-500"
          />
          <button
            type="button"
            onClick={handleConnectGitHub}
            disabled={githubLoading || !githubUrl.trim()}
            className="px-3 py-2 text-sm font-medium text-white bg-slate-600 hover:bg-slate-700 disabled:opacity-50 disabled:cursor-not-allowed rounded-lg transition-colors shrink-0"
          >
            {githubLoading ? "..." : "Connect"}
          </button>
        </div>
      </div>
    </div>
  );
}

export default DocumentUpload;
