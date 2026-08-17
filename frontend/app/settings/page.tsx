"use client";
import { useState } from "react";

const API_BASE = "http://localhost:8000/api";

export default function SettingsPage() {
  const [downloading, setDownloading] = useState(false);

  const handleExportBackup = async () => {
    setDownloading(true);
    try {
      window.open(`${API_BASE}/backup/excel/export`, "_blank");
    } catch (err) {
      console.error(err);
    } finally {
      setDownloading(false);
    }
  };

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-slate-900">System Settings & Data Backup</h1>
        <p className="text-sm text-slate-500">Configure providers and manage local Excel database backups.</p>
      </div>

      <div className="bg-white p-6 rounded-xl border border-slate-200 shadow-sm space-y-4">
        <h2 className="text-lg font-bold text-slate-900">Excel / CSV Backup & Export</h2>
        <p className="text-sm text-slate-600">
          Export your complete local database (Profiles, Businesses, Evidence, Opportunities, Leads, Outreaches) into an Excel file.
        </p>
        <button
          onClick={handleExportBackup}
          disabled={downloading}
          className="bg-emerald-600 hover:bg-emerald-700 text-white font-semibold text-xs px-4 py-2 rounded-lg transition-colors"
        >
          {downloading ? "Preparing Export..." : "Download Excel Backup (.xlsx)"}
        </button>
      </div>

      <div className="bg-white p-6 rounded-xl border border-slate-200 shadow-sm space-y-3">
        <h2 className="text-lg font-bold text-slate-900">Current Provider Config</h2>
        <div className="space-y-1 text-xs text-slate-700 font-mono bg-slate-50 p-3 rounded-lg border border-slate-100">
          <p><strong>LLM Provider:</strong> Configured in .env (Gemini / OpenRouter / Groq / Mock)</p>
          <p><strong>Database:</strong> SQLite (sql_app.db) — PostgreSQL ready via SQLAlchemy</p>
          <p><strong>Business Search:</strong> MockBusinessSearchProvider</p>
          <p><strong>Website Research:</strong> RealWebsiteResearchProvider (httpx + BeautifulSoup)</p>
          <p><strong>Email Provider:</strong> MockEmailProvider</p>
        </div>
      </div>
    </div>
  );
}
