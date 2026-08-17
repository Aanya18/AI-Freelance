"use client";
import { useEffect, useState } from "react";
import { useParams } from "next/navigation";
import Link from "next/link";

const API_BASE = "http://localhost:8000/api";

export default function LeadDetailPage() {
  const params = useParams();
  const leadId = params.id;

  const [lead, setLead] = useState<any>(null);
  const [outreach, setOutreach] = useState<any>(null);
  const [loading, setLoading] = useState(true);
  const [generating, setGenerating] = useState(false);

  useEffect(() => {
    async function fetchLeadDetails() {
      try {
        const res = await fetch(`${API_BASE}/leads/${leadId}`);
        if (res.ok) setLead(await res.json());
      } catch (err) {
        console.error(err);
      } finally {
        setLoading(false);
      }
    }
    fetchLeadDetails();
  }, [leadId]);

  const handleGenerateOutreach = async () => {
    setGenerating(true);
    try {
      const res = await fetch(`${API_BASE}/leads/${leadId}/generate-outreach`, {
        method: "POST"
      });
      if (res.ok) {
        setOutreach(await res.json());
      }
    } catch (err) {
      console.error(err);
    } finally {
      setGenerating(false);
    }
  };

  if (loading) return <p className="text-slate-500 text-sm">Loading lead details...</p>;
  if (!lead) return <p className="text-slate-500 text-sm">Lead not found.</p>;

  return (
    <div className="space-y-8">
      <div>
        <Link href="/leads" className="text-xs text-blue-600 hover:underline mb-2 inline-block">
          ← Back to Leads
        </Link>
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2">
          <h1 className="text-2xl font-bold text-slate-900">{lead.business?.name}</h1>
          <span className={`text-sm px-3 py-1 rounded-full font-bold ${
            lead.classification === 'HIGH' ? 'bg-emerald-100 text-emerald-800' :
            lead.classification === 'MEDIUM' ? 'bg-amber-100 text-amber-800' : 'bg-rose-100 text-rose-800'
          }`}>
            Score: {lead.score}/100 ({lead.classification})
          </span>
        </div>
        <p className="text-sm text-slate-500">{lead.business?.industry} • {lead.business?.location}</p>
      </div>

      {/* 1. Evidence Card */}
      <div className="bg-white p-6 rounded-xl border border-slate-200 shadow-sm space-y-4">
        <h2 className="text-lg font-bold text-slate-900">1. Evidence Collected (Facts vs Signals vs Hypotheses)</h2>
        <div className="space-y-3">
          {lead.business?.evidence_items?.map((ev: any) => (
            <div key={ev.id} className="p-3 bg-slate-50 rounded-lg border border-slate-100 text-xs space-y-1">
              <div className="flex items-center justify-between">
                <span className={`font-bold px-2 py-0.5 rounded text-[10px] ${
                  ev.evidence_type === 'FACT' ? 'bg-emerald-100 text-emerald-800' :
                  ev.evidence_type === 'SIGNAL' ? 'bg-amber-100 text-amber-800' : 'bg-slate-200 text-slate-800'
                }`}>
                  {ev.evidence_type} (Confidence: {ev.confidence})
                </span>
                <span className="text-slate-400">{ev.source_type}</span>
              </div>
              <p className="text-slate-700 mt-1">"{ev.evidence_text}"</p>
            </div>
          ))}
        </div>
      </div>

      {/* 2. Opportunity & Service Match */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        <div className="bg-white p-6 rounded-xl border border-slate-200 shadow-sm space-y-3">
          <h2 className="text-lg font-bold text-slate-900">2. Identified Opportunity</h2>
          <p className="text-sm text-slate-700 font-medium">{lead.opportunity?.potential_problem}</p>
          <p className="text-xs text-slate-500"><strong>Why it matters:</strong> {lead.opportunity?.why_it_matters}</p>
          <p className="text-xs text-slate-500"><strong>Confidence level:</strong> {lead.opportunity?.confidence}</p>
        </div>

        <div className="bg-white p-6 rounded-xl border border-slate-200 shadow-sm space-y-3">
          <h2 className="text-lg font-bold text-slate-900">3. Recommended Service Match</h2>
          <p className="text-sm font-bold text-blue-600">{lead.recommended_service?.title}</p>
          <p className="text-xs text-slate-600">{lead.recommended_service?.description}</p>
          <div>
            <p className="text-xs font-semibold text-slate-500 mb-1">Relevant Skills:</p>
            <div className="flex flex-wrap gap-1">
              {lead.recommended_service?.key_skills?.map((sk: string, idx: number) => (
                <span key={idx} className="text-[10px] bg-slate-100 text-slate-700 px-2 py-0.5 rounded">
                  {sk}
                </span>
              ))}
            </div>
          </div>
        </div>
      </div>

      {/* 4. Outreach Generation */}
      <div className="bg-white p-6 rounded-xl border border-slate-200 shadow-sm space-y-4">
        <div className="flex items-center justify-between">
          <h2 className="text-lg font-bold text-slate-900">4. Personalized Outreach Generation</h2>
          {!outreach && (
            <button
              onClick={handleGenerateOutreach}
              disabled={generating}
              className="bg-blue-600 hover:bg-blue-700 text-white text-xs font-semibold px-4 py-2 rounded-lg transition-colors disabled:opacity-50"
            >
              {generating ? "Generating..." : "Generate Outreach Draft"}
            </button>
          )}
        </div>

        {outreach && (
          <div className="bg-slate-50 p-4 rounded-lg border border-slate-200 space-y-3 text-sm">
            <p><strong>Subject:</strong> {outreach.subject}</p>
            <div className="bg-white p-3 rounded border border-slate-200 text-xs whitespace-pre-wrap text-slate-700 font-mono">
              {outreach.body}
            </div>
            <div className="flex items-center justify-between pt-2">
              <span className="text-xs text-amber-600 font-semibold">Status: DRAFT (Pending Human Review)</span>
              <Link href="/outreach" className="text-xs text-blue-600 hover:underline font-semibold">
                Go to Human Approval Dashboard →
              </Link>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
