"use client";

import { useEffect, useState } from "react";

import {
  listAdminSubscriptions,
  listAdminUsage,
  listAdminUsers,
  type AdminSubscriptionSummary,
  type AdminUsageSummary,
  type AdminUserSummary,
} from "@/lib/api";


export function AdminPanel() {
  const [users, setUsers] = useState<AdminUserSummary[]>([]);
  const [subscriptions, setSubscriptions] = useState<AdminSubscriptionSummary[]>([]);
  const [usage, setUsage] = useState<AdminUsageSummary[]>([]);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    async function load() {
      try {
        const [usersData, subscriptionData, usageData] = await Promise.all([
          listAdminUsers(),
          listAdminSubscriptions(),
          listAdminUsage(),
        ]);
        setUsers(usersData);
        setSubscriptions(subscriptionData);
        setUsage(usageData);
      } catch (loadError) {
        setError(loadError instanceof Error ? loadError.message : "Unable to load admin data.");
      }
    }

    void load();
  }, []);

  if (error) {
    return (
      <div className="rounded-[2rem] border border-coral/20 bg-coral/10 px-5 py-4 text-sm text-coral">
        {error}
      </div>
    );
  }

  return (
    <div className="space-y-6">
      <Section title="Users">
        {users.map((user) => (
          <Row
            key={user.id}
            primary={`${user.email} • ${user.plan}`}
            secondary={`${user.credits} credits`}
          />
        ))}
      </Section>
      <Section title="Subscriptions">
        {subscriptions.map((subscription) => (
          <Row
            key={subscription.id}
            primary={`${subscription.plan_id} • ${subscription.status}`}
            secondary={subscription.stripe_subscription_id}
          />
        ))}
      </Section>
      <Section title="Usage">
        {usage.map((entry) => (
          <Row
            key={entry.id}
            primary={`${entry.words_used} words • ${entry.entry_type}`}
            secondary={entry.document_id}
          />
        ))}
      </Section>
    </div>
  );
}


function Section({
  title,
  children,
}: {
  title: string;
  children: React.ReactNode;
}) {
  return (
    <section className="rounded-[2rem] border border-black/10 bg-white/65 p-6">
      <h2 className="font-display text-3xl text-ink">{title}</h2>
      <div className="mt-5 space-y-3">{children}</div>
    </section>
  );
}


function Row({ primary, secondary }: { primary: string; secondary: string }) {
  return (
    <article className="rounded-3xl bg-mist px-4 py-4 text-sm">
      <div className="font-medium text-ink">{primary}</div>
      <div className="mt-2 text-ink/60">{secondary}</div>
    </article>
  );
}
