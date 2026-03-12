"use client";

import { useEffect, useState } from "react";

import { listScans, type ScanHistoryItem } from "@/lib/api";


export function ScanHistory() {
  const [items, setItems] = useState<ScanHistoryItem[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    async function loadHistory() {
      try {
        const response = await listScans();
        setItems(response);
      } catch {
        setError("Login to view saved scans.");
      } finally {
        setLoading(false);
      }
    }

    void loadHistory();
  }, []);

  return (
    <section className="rounded-[2rem] border border-black/10 bg-white/65 p-6">
      <div className="flex items-center justify-between">
        <h2 className="font-display text-3xl text-ink">Recent Scans</h2>
        <span className="text-sm text-ink/60">{loading ? "Loading..." : `${items.length} items`}</span>
      </div>
      {error ? <p className="mt-5 text-sm text-coral">{error}</p> : null}
      {items.length ? (
        <div className="mt-5 space-y-3">
          {items.map((item) => (
            <article key={item.document_id} className="rounded-3xl bg-mist px-4 py-4 text-sm">
              <div className="flex items-center justify-between gap-3">
                <div className="font-medium text-ink">{item.title}</div>
                <div className="text-ink/60">{new Date(item.created_at).toLocaleString()}</div>
              </div>
              <div className="mt-3 flex flex-wrap gap-3 text-ink/75">
                <span>{item.word_count} words</span>
                <span>AI {Math.round(item.ai_score * 100)}%</span>
                <span>Plagiarism {Math.round(item.plagiarism_score * 100)}%</span>
              </div>
            </article>
          ))}
        </div>
      ) : !error ? (
        <p className="mt-5 text-sm leading-7 text-ink/70">
          Run a scan to start building a history of stored reports.
        </p>
      ) : null}
    </section>
  );
}
