"use client";
import { useEffect, useState } from "react";
import Link from "next/link";

const API_BASE = "http://localhost:8000/api";

export default function OpportunitiesPage() {
  const [opportunities, setOpportunities] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    async function fetchOpps() {
      try {
        const res = await fetch(`${API_BASE}/opportunities`);
        if (res.ok) setOpportunities(await res.json());
      } catch (err) {
        console.error(err);
      } finally {
        setLoading(false);
      }
    }
    fetchOpps();
  }, []);

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-slate-900">Detected Opportunities</h1>
        <p className="text-sm text-slate-500">Operational problems identified from public evidence across businesses.</p>
      </div>

      {loading ? (
        <p className="text-slate-500 text-sm">Loading opportunities...</p>
      ) : (
        <div className="space-y-4">
          {opportunities.length === 0 ? (
            <p className="text-slate-500 text-sm bg-white p-6 rounded-xl border border-slate-200">
              No opportunities analyzed yet. Go to Businesses and analyze businesses to detect opportunities.
            </p>
          ) : (
            opportunities.map((o) => (
              <div key={o.id} className="bg-white p-5 rounded-xl border border-slate-200 shadow-sm space-y-2">
                <div className="flex items-center justify-between">
                  <span className="font-bold text-slate-900 text-base">{o.potential_problem}</span>
                  <span className="text-xs px-2.5 py-1 rounded-full bg-blue-50 text-blue-700 font-semibold">
                    Confidence: {o.confidence}
                  </span>
                </div>
                <p className="text-xs text-slate-600"><strong>Why it matters:</strong> {o.why_it_matters}</p>
              </div>
            ))
          )}
        </div>
      )}
    </div>
  );
}
