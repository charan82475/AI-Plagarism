import { AuthGuard } from "@/components/auth-guard";
import { BillingSummaryCard } from "@/components/billing-summary";
import { DashboardSession } from "@/components/dashboard-session";
import { ScanHistory } from "@/components/scan-history";
import { ScanForm } from "@/components/scan-form";


export default function DashboardPage() {
  return (
    <AuthGuard>
      <section className="space-y-8">
        <div className="flex flex-wrap items-end justify-between gap-4">
          <div>
            <p className="text-sm uppercase tracking-[0.2em] text-ink/50">Dashboard</p>
            <h1 className="font-display text-5xl text-ink">Scan content, inspect results, and prepare reports.</h1>
          </div>
        </div>
        <div className="flex flex-wrap gap-4">
          <DashboardSession />
          <BillingSummaryCard />
        </div>
        <ScanForm />
        <ScanHistory />
      </section>
    </AuthGuard>
  );
}
