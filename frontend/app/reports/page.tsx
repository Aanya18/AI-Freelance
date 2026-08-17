"use client";
import { useEffect, useState } from "react";

const API_BASE = "http://localhost:8000/api";

export default function ReportsPage() {
  const [report, setReport] = useState<any>(null);
  const [loading, setLoading] = useState(true);

  const fetchReport = async () => {
    setLoading(true);
    try {
      const res = await fetch(`${API_BASE}/reports/daily`);
      if (res.ok) setReport(await res.json());
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  const handleGenerate = async () => {
    setLoading(true);
    try {
      const res = await fetch(`${API_BASE}/reports/daily/generate`, { method: "POST" });
      if (res.ok) setReport(await res.json());
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchReport();
  }, []);

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-slate-900">Daily Executive Summary Report</h1>
          <p className="text-sm text-slate-500">Pipeline snapshot and top 5 opportunity breakdown.</p>
        </div>
        <button
          onClick={handleGenerate}
          className="bg-blue-600 hover:bg-blue-700 text-white font-semibold text-xs px-4 py-2 rounded-lg transition-colors"
        >
          Re-generate Today's Report
        </button>
      </div>

      {loading ? (
        <p className="text-slate-500 text-sm">Loading daily report...</p>
      ) : report ? (
        <div className="space-y-6">
          {/* Summary Metric Grid */}
          <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
            <div className="bg-white p-4 rounded-xl border border-slate-200 shadow-sm">
              <p className="text-xs text-slate-500">Researched</p>
              <p className="text-2xl font-bold text-slate-900 mt-1">{report.summary_json?.businesses_researched}</p>
            </div>
            <div className="bg-white p-4 rounded-xl border border-slate-200 shadow-sm">
              <p className="text-xs text-slate-500">Qualified Leads</p>
              <p className="text-2xl font-bold text-blue-600 mt-1">{report.summary_json?.qualified_leads}</p>
            </div>
            <div className="bg-white p-4 rounded-xl border border-slate-200 shadow-sm">
              <p className="text-xs text-slate-500">Outreach Sent</p>
              <p className="text-2xl font-bold text-emerald-600 mt-1">{report.summary_json?.outreach_sent}</p>
            </div>
            <div className="bg-white p-4 rounded-xl border border-slate-200 shadow-sm">
              <p className="text-xs text-slate-500">Follow-ups Due</p>
              <p className="text-2xl font-bold text-amber-600 mt-1">{report.summary_json?.followups_due}</p>
            </div>
          </div>

          {/* Top 5 Opportunities Table */}
          <div className="bg-white rounded-xl border border-slate-200 shadow-sm p-6 space-y-4">
            <h2 className="text-lg font-bold text-slate-900">TOP 5 OPPORTUNITIES</h2>
            <div className="divide-y divide-slate-100">
              {report.top_opportunities_json?.map((opp: any, idx: number) => (
                <div key={idx} className="py-3 space-y-1">
                  <div className="flex items-center justify-between">
                    <span className="font-bold text-slate-900 text-sm">{opp.business_name}</span>
                    <span className="text-xs bg-emerald-100 text-emerald-800 font-bold px-2.5 py-0.5 rounded-full">
                      Score: {opp.score}/100
                    </span>
                  </div>
                  <p className="text-xs text-slate-700"><strong>Opportunity:</strong> {opp.opportunity}</p>
                  <p className="text-xs text-blue-600"><strong>Recommended Service:</strong> {opp.recommended_service}</p>
                  <p className="text-[11px] text-slate-400">Next Action: {opp.next_action}</p>
                </div>
              ))}
            </div>
          </div>
        </div>
      ) : (
        <p className="text-slate-500 text-sm">No report available.</p>
      )}
    </div>
  );
}
