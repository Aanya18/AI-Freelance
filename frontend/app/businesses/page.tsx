"use client";
import { useEffect, useState } from "react";

const API_BASE = "http://localhost:8000/api";

export default function BusinessesPage() {
  const [businesses, setBusinesses] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);
  const [locationFilter, setLocationFilter] = useState("Jaipur");
  const [industryFilter, setIndustryFilter] = useState("");

  const fetchBusinesses = async () => {
    setLoading(true);
    try {
      const params = new URLSearchParams();
      if (locationFilter) params.append("location", locationFilter);
      if (industryFilter) params.append("industry", industryFilter);

      const res = await fetch(`${API_BASE}/businesses?${params.toString()}`);
      if (res.ok) setBusinesses(await res.json());
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchBusinesses();
  }, []);

  return (
    <div className="space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-slate-900">Discovered Businesses</h1>
          <p className="text-sm text-slate-500">Explore target businesses for operational opportunity research.</p>
        </div>
      </div>

      {/* Filter Bar */}
      <div className="bg-white p-4 rounded-xl border border-slate-200 shadow-sm flex flex-wrap gap-4 items-center">
        <div>
          <label className="block text-xs font-semibold text-slate-600 mb-1">Location</label>
          <input
            type="text"
            value={locationFilter}
            onChange={(e) => setLocationFilter(e.target.value)}
            className="border border-slate-300 rounded-lg px-3 py-1.5 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
            placeholder="e.g. Jaipur"
          />
        </div>
        <div>
          <label className="block text-xs font-semibold text-slate-600 mb-1">Industry</label>
          <input
            type="text"
            value={industryFilter}
            onChange={(e) => setIndustryFilter(e.target.value)}
            className="border border-slate-300 rounded-lg px-3 py-1.5 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
            placeholder="e.g. Manufacturing"
          />
        </div>
        <button
          onClick={fetchBusinesses}
          className="mt-5 bg-blue-600 hover:bg-blue-700 text-white font-medium px-4 py-1.5 rounded-lg text-sm transition-colors"
        >
          Filter / Search
        </button>
      </div>

      {/* Business List Grid */}
      {loading ? (
        <p className="text-slate-500 text-sm">Loading businesses...</p>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          {businesses.map((b) => (
            <div key={b.id} className="bg-white p-5 rounded-xl border border-slate-200 shadow-sm space-y-3">
              <div className="flex items-start justify-between">
                <div>
                  <h3 className="font-bold text-slate-900 text-lg">{b.name}</h3>
                  <p className="text-xs text-slate-500 font-medium">{b.industry} • {b.location}</p>
                </div>
                <span className="text-xs px-2.5 py-1 rounded-full bg-slate-100 text-slate-700 font-medium">
                  {b.status}
                </span>
              </div>
              <p className="text-sm text-slate-600 line-clamp-2">{b.description || "No description provided."}</p>
              <div className="pt-2 border-t border-slate-100 flex items-center justify-between text-xs text-slate-500">
                <span>Website: {b.website ? <a href={b.website} target="_blank" rel="noreferrer" className="text-blue-600 hover:underline">{b.website}</a> : <span className="text-slate-400">None</span>}</span>
                <span>Contact: {b.contact_channel || "N/A"}</span>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
