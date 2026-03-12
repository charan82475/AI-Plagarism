import { PricingCards } from "@/components/pricing-cards";


export default function PricingPage() {
  return (
    <section className="space-y-8">
      <div className="max-w-3xl space-y-4">
        <p className="text-sm uppercase tracking-[0.2em] text-ink/50">Pricing</p>
        <h1 className="font-display text-5xl text-ink">Start free, upgrade when scanning becomes routine.</h1>
        <p className="text-lg leading-8 text-ink/75">
          Use low-friction student plans for individual scans or move to educator tiers for
          classroom workflows and larger monthly word capacity.
        </p>
      </div>
      <PricingCards />
    </section>
  );
}
