import { FeatureGrid } from "@/components/feature-grid";
import { Hero } from "@/components/hero";
import { PricingCards } from "@/components/pricing-cards";


export default function HomePage() {
  return (
    <div className="space-y-16">
      <Hero />
      <FeatureGrid />
      <section className="space-y-6">
        <div>
          <p className="text-sm uppercase tracking-[0.2em] text-ink/50">Pricing</p>
          <h2 className="font-display text-4xl text-ink">Simple plans built around word credits.</h2>
        </div>
        <PricingCards />
      </section>
    </div>
  );
}
