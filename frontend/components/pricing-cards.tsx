"use client";

import { createCheckoutSession } from "@/lib/api";

const plans = [
  {
    id: "free",
    name: "Free",
    price: "INR 0",
    summary: "1,000 words/day"
  },
  {
    id: "student",
    name: "Student",
    price: "INR 299",
    summary: "20,000 words/month"
  },
  {
    id: "pro",
    name: "Pro",
    price: "INR 799",
    summary: "100,000 words/month"
  },
  {
    id: "educator",
    name: "Educator",
    price: "INR 2,499",
    summary: "Batch scans and classroom tools"
  }
];

export function PricingCards() {
  async function handleUpgrade(planId: string) {
    const token = window.localStorage.getItem("veritext_token");
    if (!token) {
      window.location.href = "/login";
      return;
    }

    try {
      const response = await createCheckoutSession(planId);
      window.location.href = response.checkout_url;
    } catch {
      window.alert("Unable to start checkout.");
    }
  }

  return (
    <section className="grid gap-5 md:grid-cols-2 xl:grid-cols-4">
      {plans.map((plan) => (
        <article
          key={plan.id}
          className="rounded-[1.75rem] border border-black/10 bg-white/70 p-6"
        >
          <div className="text-sm uppercase tracking-[0.2em] text-ink/50">{plan.name}</div>
          <div className="mt-4 font-display text-4xl text-ink">{plan.price}</div>
          <p className="mt-3 text-sm text-ink/75">{plan.summary}</p>
          <button
            type="button"
            onClick={() => void handleUpgrade(plan.id)}
            className="mt-5 rounded-full bg-ink px-5 py-3 text-sm text-white"
          >
            Choose Plan
          </button>
        </article>
      ))}
    </section>
  );
}
