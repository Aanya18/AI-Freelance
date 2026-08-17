"use client";
import { useEffect, useState } from "react";

const API_BASE = "http://localhost:8000/api";

export default function FollowupsPage() {
  const [followups, setFollowups] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);

  const fetchFollowups = async () => {
    setLoading(true);
    try {
      const res = await fetch(`${API_BASE}/followups`);
      if (res.ok) setFollowups(await res.json());
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchFollowups();
  }, []);

  const handleExecute = async (id: number) => {
    try {
      const res = await fetch(`${API_BASE}/followups/${id}/execute`, { method: "POST" });
      if (res.ok) fetchFollowups();
    } catch (err) {
      console.error(err);
    }
  };

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-slate-900">Follow-up Tracking</h1>
        <p className="text-sm text-slate-500">Automated sequence rules (Day 4 & Day 8 follow-ups after initial contact).</p>
      </div>

      {loading ? (
        <p className="text-slate-500 text-sm">Loading follow-ups...</p>
      ) : (
        <div className="space-y-4">
          {followups.length === 0 ? (
            <p className="text-slate-500 text-sm bg-white p-6 rounded-xl border border-slate-200">No scheduled follow-ups yet.</p>
          ) : (
            followups.map((f) => (
              <div key={f.id} className="bg-white p-5 rounded-xl border border-slate-200 shadow-sm space-y-3">
                <div className="flex items-center justify-between">
                  <span className="font-bold text-slate-900 text-sm">Follow-up #{f.sequence_number}</span>
                  <span className={`text-xs px-2.5 py-1 rounded-full font-bold ${
                    f.status === 'SENT' ? 'bg-emerald-100 text-emerald-800' :
                    f.status === 'PENDING' ? 'bg-amber-100 text-amber-800' : 'bg-slate-100 text-slate-600'
                  }`}>
                    {f.status}
                  </span>
                </div>
                <p className="text-xs text-slate-600"><strong>Notes:</strong> {f.notes}</p>
                <div className="flex items-center justify-between text-xs text-slate-400 pt-2 border-t border-slate-100">
                  <span>Scheduled: {new Date(f.scheduled_at).toLocaleDateString()}</span>
                  {f.status === "PENDING" && (
                    <button
                      onClick={() => handleExecute(f.id)}
                      className="bg-blue-600 hover:bg-blue-700 text-white font-semibold text-xs px-3 py-1 rounded transition-colors"
                    >
                      Execute Follow-up
                    </button>
                  )}
                </div>
              </div>
            ))
          )}
        </div>
      )}
    </div>
  );
}
