"use client";
import { useEffect, useState } from "react";

const API_BASE = "http://localhost:8000/api";

export default function OutreachPage() {
  const [outreaches, setOutreaches] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);
  const [editingId, setEditingId] = useState<number | null>(null);
  const [editSubject, setEditSubject] = useState("");
  const [editBody, setEditBody] = useState("");

  const fetchOutreaches = async () => {
    setLoading(true);
    try {
      const res = await fetch(`${API_BASE}/outreach`);
      if (res.ok) setOutreaches(await res.json());
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchOutreaches();
  }, []);

  const handleApprove = async (id: number) => {
    try {
      const payload = editingId === id ? { subject: editSubject, body: editBody } : {};
      const res = await fetch(`${API_BASE}/outreach/${id}/approve`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload)
      });
      if (res.ok) {
        setEditingId(null);
        fetchOutreaches();
      }
    } catch (err) {
      console.error(err);
    }
  };

  const handleReject = async (id: number) => {
    try {
      const res = await fetch(`${API_BASE}/outreach/${id}/reject`, { method: "POST" });
      if (res.ok) fetchOutreaches();
    } catch (err) {
      console.error(err);
    }
  };

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-slate-900">Human Approval Dashboard</h1>
        <p className="text-sm text-slate-500">Review, edit, approve, or reject AI-generated outreach drafts before sending.</p>
      </div>

      {loading ? (
        <p className="text-slate-500 text-sm">Loading outreach messages...</p>
      ) : (
        <div className="space-y-4">
          {outreaches.length === 0 ? (
            <p className="text-slate-500 text-sm bg-white p-6 rounded-xl border border-slate-200">No outreach drafts generated yet.</p>
          ) : (
            outreaches.map((o) => (
              <div key={o.id} className="bg-white p-6 rounded-xl border border-slate-200 shadow-sm space-y-4">
                <div className="flex items-center justify-between">
                  <span className="text-xs font-semibold text-slate-500">Recipient: {o.recipient_email}</span>
                  <span className={`text-xs px-2.5 py-1 rounded-full font-bold ${
                    o.status === 'SENT' ? 'bg-emerald-100 text-emerald-800' :
                    o.status === 'DRAFT' ? 'bg-amber-100 text-amber-800' : 'bg-rose-100 text-rose-800'
                  }`}>
                    {o.status}
                  </span>
                </div>

                {editingId === o.id ? (
                  <div className="space-y-3">
                    <div>
                      <label className="block text-xs font-semibold text-slate-600 mb-1">Subject</label>
                      <input
                        type="text"
                        value={editSubject}
                        onChange={(e) => setEditSubject(e.target.value)}
                        className="w-full border border-slate-300 rounded-lg p-2 text-sm"
                      />
                    </div>
                    <div>
                      <label className="block text-xs font-semibold text-slate-600 mb-1">Body</label>
                      <textarea
                        rows={6}
                        value={editBody}
                        onChange={(e) => setEditBody(e.target.value)}
                        className="w-full border border-slate-300 rounded-lg p-2 text-sm font-mono"
                      />
                    </div>
                  </div>
                ) : (
                  <div className="space-y-2">
                    <p className="font-bold text-slate-900 text-base">{o.subject}</p>
                    <p className="text-xs text-slate-700 whitespace-pre-wrap bg-slate-50 p-3 rounded-lg border border-slate-100 font-mono">
                      {o.body}
                    </p>
                  </div>
                )}

                {o.status === "DRAFT" && (
                  <div className="flex items-center space-x-3 pt-2">
                    <button
                      onClick={() => handleApprove(o.id)}
                      className="bg-emerald-600 hover:bg-emerald-700 text-white font-semibold text-xs px-4 py-2 rounded-lg transition-colors"
                    >
                      [Approve & Send]
                    </button>
                    {editingId !== o.id ? (
                      <button
                        onClick={() => { setEditingId(o.id); setEditSubject(o.subject); setEditBody(o.body); }}
                        className="bg-slate-200 hover:bg-slate-300 text-slate-800 font-semibold text-xs px-4 py-2 rounded-lg transition-colors"
                      >
                        [Edit]
                      </button>
                    ) : (
                      <button
                        onClick={() => setEditingId(null)}
                        className="bg-slate-200 text-slate-600 font-semibold text-xs px-4 py-2 rounded-lg"
                      >
                        Cancel Edit
                      </button>
                    )}
                    <button
                      onClick={() => handleReject(o.id)}
                      className="bg-rose-100 hover:bg-rose-200 text-rose-800 font-semibold text-xs px-4 py-2 rounded-lg transition-colors"
                    >
                      [Reject]
                    </button>
                  </div>
                )}
              </div>
            ))
          )}
        </div>
      )}
    </div>
  );
}
