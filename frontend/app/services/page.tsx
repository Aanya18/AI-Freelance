"use client";
import { useEffect, useState } from "react";

const API_BASE = "http://localhost:8000/api";

export default function ProfilePage() {
  const [profile, setProfile] = useState<any>(null);
  const [services, setServices] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    async function fetchData() {
      try {
        const [pRes, sRes] = await Promise.all([
          fetch(`${API_BASE}/profile`),
          fetch(`${API_BASE}/services`)
        ]);
        if (pRes.ok) setProfile(await pRes.json());
        if (sRes.ok) setServices(await sRes.json());
      } catch (err) {
        console.error(err);
      } finally {
        setLoading(false);
      }
    }
    fetchData();
  }, []);

  return (
    <div className="space-y-8">
      <div>
        <h1 className="text-2xl font-bold text-slate-900">Profile & Configured Services</h1>
        <p className="text-sm text-slate-500">Your capabilities and service offerings used by the AI agent for lead matching.</p>
      </div>

      {loading ? (
        <p className="text-slate-500 text-sm">Loading profile data...</p>
      ) : (
        <>
          {/* Profile Card */}
          {profile && (
            <div className="bg-white p-6 rounded-xl border border-slate-200 shadow-sm space-y-4">
              <div className="flex items-center justify-between">
                <div>
                  <h2 className="text-xl font-bold text-slate-900">{profile.name}</h2>
                  <p className="text-sm text-blue-600 font-semibold">{profile.title}</p>
                </div>
                <span className="text-xs text-slate-500 bg-slate-100 px-3 py-1 rounded-full">{profile.email}</span>
              </div>
              <p className="text-sm text-slate-600">{profile.bio}</p>

              <div>
                <h3 className="text-xs font-bold uppercase text-slate-400 mb-2">Technical Skills</h3>
                <div className="flex flex-wrap gap-2">
                  {profile.skills?.map((sk: any) => (
                    <span key={sk.id} className="text-xs bg-slate-100 text-slate-700 px-2.5 py-1 rounded-md font-medium">
                      {sk.name} <span className="text-slate-400 text-[10px]">({sk.category})</span>
                    </span>
                  ))}
                </div>
              </div>
            </div>
          )}

          {/* Services List */}
          <div className="space-y-4">
            <h2 className="text-lg font-bold text-slate-900">10 Configured Services to Match</h2>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              {services.map((srv) => (
                <div key={srv.id} className="bg-white p-5 rounded-xl border border-slate-200 shadow-sm space-y-3">
                  <h3 className="font-bold text-slate-900 text-base">{srv.title}</h3>
                  <p className="text-sm text-slate-600">{srv.description}</p>
                  <div>
                    <p className="text-xs font-semibold text-slate-500 mb-1">Key Skills:</p>
                    <div className="flex flex-wrap gap-1.5">
                      {srv.key_skills?.map((sk: string, idx: number) => (
                        <span key={idx} className="text-[11px] bg-blue-50 text-blue-700 font-medium px-2 py-0.5 rounded">
                          {sk}
                        </span>
                      ))}
                    </div>
                  </div>
                </div>
              ))}
            </div>
          </div>
        </>
      )}
    </div>
  );
}
