import { AdminPanel } from "@/components/admin-panel";
import { AuthGuard } from "@/components/auth-guard";


export default function AdminPage() {
  return (
    <AuthGuard>
      <section className="space-y-8">
        <div className="max-w-3xl space-y-4">
          <p className="text-sm uppercase tracking-[0.2em] text-ink/50">Admin</p>
          <h1 className="font-display text-5xl text-ink">Inspect users, subscriptions, and usage.</h1>
          <p className="text-lg leading-8 text-ink/75">
            Internal operations view for billing support and subscription debugging.
          </p>
        </div>
        <AdminPanel />
      </section>
    </AuthGuard>
  );
}
