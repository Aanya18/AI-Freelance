"use client";
import { useEffect, useState } from "react";
import Link from "next/link";

const API_BASE = "http://localhost:8000/api";

export default function Home() {
  const [profile, setProfile] = useState<any>(null);
  const [businesses, setBusinesses] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    async function fetchData() {
      try {
        const [profRes, bizRes] = await Promise.all([
          fetch(`${API_BASE}/profile`),
          fetch(`${API_BASE}/businesses`)
        ]);
        if (profRes.ok) setProfile(await profRes.json());
        if (bizRes.ok) setBusinesses(await bizRes.json());
      } catch (err) {
        console.error("Error fetching data:", err);
      } finally {
        setLoading(false);
      }
    }
    fetchData();
  }, []);

  return (
    <div className="space-y-8">
      {/* Header Banner */}
      <div className="bg-slate-900 text-white p-6 rounded-xl shadow-md border border-slate-800">
        <h1 className="text-2xl font-bold">Welcome back, {profile ? profile.name : "Ananya"} 👋</h1>
        <p className="text-slate-400 mt-1">
          {profile ? profile.title : "Software & AI Engineer"} — AI Freelance Opportunity Discovery & Outreach Agent
        </p>
      </div>

      {/* Metrics Summary Grid */}
      <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
        <div className="bg-white p-5 rounded-xl border border-slate-200 shadow-sm">
          <p className="text-xs text-slate-500 uppercase font-semibold">Researched Businesses</p>
          <p className="text-3xl font-bold text-slate-900 mt-2">{businesses.length}</p>
        </div>
        <div className="bg-white p-5 rounded-xl border border-slate-200 shadow-sm">
          <p className="text-xs text-slate-500 uppercase font-semibold">Qualified Leads</p>
          <p className="text-3xl font-bold text-blue-600 mt-2">0</p>
        </div>
        <div className="bg-white p-5 rounded-xl border border-slate-200 shadow-sm">
          <p className="text-xs text-slate-500 uppercase font-semibold">Outreach Prepared</p>
          <p className="text-3xl font-bold text-amber-600 mt-2">0</p>
        </div>
        <div className="bg-white p-5 rounded-xl border border-slate-200 shadow-sm">
          <p className="text-xs text-slate-500 uppercase font-semibold">Outreach Sent</p>
          <p className="text-3xl font-bold text-emerald-600 mt-2">0</p>
        </div>
      </div>

      {/* Recent Researched Businesses */}
      <div className="bg-white rounded-xl border border-slate-200 shadow-sm p-6">
        <div className="flex items-center justify-between mb-4">
          <h2 className="text-lg font-bold text-slate-900">Discovered Businesses</h2>
          <Link href="/businesses" className="text-sm text-blue-600 hover:underline font-medium">
            View All ({businesses.length}) →
          </Link>
        </div>
        {loading ? (
          <p className="text-slate-500 text-sm">Loading businesses...</p>
        ) : (
          <div className="divide-y divide-slate-100">
            {businesses.slice(0, 5).map((b) => (
              <div key={b.id} className="py-3 flex items-center justify-between">
                <div>
                  <p className="font-semibold text-slate-900">{b.name}</p>
                  <p className="text-xs text-slate-500">{b.industry} • {b.location}</p>
                </div>
                <span className="text-xs px-2.5 py-1 rounded-full bg-slate-100 text-slate-700 font-medium">
                  {b.status}
                </span>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
