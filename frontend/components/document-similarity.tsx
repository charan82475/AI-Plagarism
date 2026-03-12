"use client";

import { useEffect, useState } from "react";

import { getSimilarDocuments, type SimilarDocument } from "@/lib/api";


export function DocumentSimilarity({ documentId }: { documentId: string | null }) {
  const [items, setItems] = useState<SimilarDocument[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    async function loadSimilarity() {
      if (!documentId) {
        setItems([]);
        setError(null);
        return;
      }

      setLoading(true);
      setError(null);
      try {
        const response = await getSimilarDocuments(documentId);
        setItems(response);
      } catch (loadError) {
        setItems([]);
        setError(
          loadError instanceof Error
            ? loadError.message
            : "Unable to load similar documents."
        );
      } finally {
        setLoading(false);
      }
    }

    void loadSimilarity();
  }, [documentId]);

  return (
    <section className="rounded-[2rem] border border-black/10 bg-white/65 p-6">
      <div className="flex items-center justify-between">
        <h2 className="font-display text-3xl text-ink">Similar Documents</h2>
        <span className="text-sm text-ink/60">{loading ? "Loading..." : `${items.length} matches`}</span>
      </div>
      {error ? (
        <p className="mt-5 text-sm leading-7 text-coral">{error}</p>
      ) : items.length ? (
        <div className="mt-5 space-y-3">
          {items.map((item) => (
            <article key={item.document_id} className="rounded-3xl bg-mist px-4 py-4 text-sm">
              <div className="flex items-center justify-between gap-3">
                <div className="font-medium text-ink">{item.title}</div>
                <div className="text-ink/60">{Math.round(item.similarity * 100)}%</div>
              </div>
              <p className="mt-3 text-ink/75">{item.matched_sentence}</p>
              <div className="mt-3 text-xs uppercase tracking-[0.18em] text-ink/50">
                {new Date(item.created_at).toLocaleString()}
              </div>
            </article>
          ))}
        </div>
      ) : (
        <p className="mt-5 text-sm leading-7 text-ink/70">
          Run more scans to build a private similarity index for this account.
        </p>
      )}
    </section>
  );
}
