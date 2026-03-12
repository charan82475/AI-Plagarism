"use client";

import { useEffect, useState } from "react";

import { getBillingSummary, type BillingSummary } from "@/lib/api";


export function BillingSummaryCard() {
  const [summary, setSummary] = useState<BillingSummary | null>(null);

  useEffect(() => {
    async function loadSummary() {
      try {
        const response = await getBillingSummary();
        setSummary(response);
      } catch {}
    }

    void loadSummary();
  }, []);

  return (
    <div className="rounded-3xl border border-black/10 bg-white/60 px-5 py-4 text-sm text-ink/80">
      {summary ? (
        <div className="flex flex-wrap items-center gap-4">
          <span>{summary.plan_name}</span>
          <span>{summary.credits_remaining} credits</span>
          <span>INR {summary.price_inr}/mo</span>
        </div>
      ) : (
        <span>Loading billing...</span>
      )}
    </div>
  );
}
