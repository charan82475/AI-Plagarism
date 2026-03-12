"use client";

import Link from "next/link";
import { useEffect, useState } from "react";

import { getBillingSummary, type BillingSummary } from "@/lib/api";


export function ClassroomAccessNotice({
  children,
}: {
  children: React.ReactNode;
}) {
  const [summary, setSummary] = useState<BillingSummary | null>(null);
  const [loaded, setLoaded] = useState(false);

  useEffect(() => {
    async function loadSummary() {
      try {
        const response = await getBillingSummary();
        setSummary(response);
      } finally {
        setLoaded(true);
      }
    }

    void loadSummary();
  }, []);

  if (!loaded) {
    return (
      <div className="rounded-[2rem] border border-black/10 bg-white/70 px-5 py-4 text-sm text-ink/70">
        Checking plan access...
      </div>
    );
  }

  if (!summary || summary.plan_id !== "educator") {
    return (
      <div className="rounded-[2rem] border border-gold/20 bg-gold/10 px-5 py-4 text-sm text-ink/80">
        Classroom tools require the Educator plan. Current plan: {summary?.plan_name ?? "Unknown"}.{" "}
        <Link href="/pricing" className="text-coral">
          Upgrade on the pricing page
        </Link>
        .
      </div>
    );
  }

  return <>{children}</>;
}
