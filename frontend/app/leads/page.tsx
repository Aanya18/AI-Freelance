"use client";
import { useEffect, useState } from "react";
import Link from "next/link";

const API_BASE = "http://localhost:8000/api";

export default function LeadsPage() {
  const [leads, setLeads] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);

  const fetchLeads = async () => {
    setLoading(true);
    try {
      const res = await fetch(`${API_BASE}/leads`);
      if (res.ok) setLeads(await res.json());
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchLeads();
  }, []);

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-slate-900">Qualified Leads & Opportunity Scoring</h1>
          <p className="text-sm text-slate-500">Scored freelance leads mapped to your skills.</p>
        </div>
      </div>

      {loading ? (
        <p className="text-slate-500 text-sm">Loading qualified leads...</p>
      ) : (
        <div className="space-y-4">
          {leads.length === 0 ? (
            <div className="bg-white p-8 rounded-xl border border-slate-200 text-center space-y-3">
              <p className="text-slate-600 font-medium">No analyzed leads yet.</p>
              <p className="text-xs text-slate-400">Go to Businesses and click "Analyze" to run the LangGraph pipeline.</p>
              <Link href="/businesses" className="inline-block bg-blue-600 text-white text-xs font-semibold px-4 py-2 rounded-lg">
                Go to Businesses →
              </Link>
            </div>
          ) : (
            leads.map((l) => (
              <div key={l.id} className="bg-white p-5 rounded-xl border border-slate-200 shadow-sm space-y-3">
                <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2">
                  <div>
                    <h3 className="text-lg font-bold text-slate-900">{l.business?.name}</h3>
                    <p className="text-xs text-slate-500 font-medium">{l.business?.industry} • {l.business?.location}</p>
                  </div>
                  <div className="flex items-center space-x-2">
                    <span className={`text-xs px-3 py-1 rounded-full font-bold ${
                      l.classification === 'HIGH' ? 'bg-emerald-100 text-emerald-800' :
                      l.classification === 'MEDIUM' ? 'bg-amber-100 text-amber-800' : 'bg-rose-100 text-rose-800'
                    }`}>
                      Score: {l.score}/100 ({l.classification})
                    </span>
                    <span className="text-xs px-2.5 py-1 rounded-full bg-slate-100 text-slate-700 font-medium">
                      {l.status}
                    </span>
                  </div>
                </div>

                {l.opportunity && (
                  <div className="bg-slate-50 p-3 rounded-lg border border-slate-100 text-xs text-slate-700 space-y-1">
                    <p className="font-semibold text-slate-900">Detected Opportunity:</p>
                    <p>{l.opportunity.potential_problem}</p>
                  </div>
                )}

                {l.recommended_service && (
                  <div className="flex items-center justify-between text-xs text-slate-600 pt-1">
                    <span><strong>Matched Service:</strong> {l.recommended_service.title}</span>
                    <Link href={`/leads/${l.id}`} className="text-blue-600 font-semibold hover:underline">
                      View Full Details & Evidence →
                    </Link>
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
