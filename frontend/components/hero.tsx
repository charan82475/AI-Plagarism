import Link from "next/link";


export function Hero() {
  return (
    <section className="grid gap-10 lg:grid-cols-[1.1fr_0.9fr] lg:items-center">
      <div className="space-y-6">
        <div className="inline-flex rounded-full border border-coral/30 bg-white/60 px-4 py-2 text-sm text-ink/80">
          AI risk scoring, plagiarism detection, and classroom similarity checks
        </div>
        <h1 className="font-display text-5xl leading-tight text-ink md:text-6xl">
          Detect AI writing and plagiarism with reports teams can act on.
        </h1>
        <p className="max-w-2xl text-lg leading-8 text-ink/75">
          Built for educators, writing teams, and publishing workflows that need fast analysis,
          sentence-level highlights, and simple credit-based pricing.
        </p>
        <div className="flex flex-wrap gap-4">
          <Link
            href="/dashboard"
            className="rounded-full bg-ink px-6 py-3 text-white transition hover:bg-pine"
          >
            Start Scanning
          </Link>
          <Link
            href="/pricing"
            className="rounded-full border border-ink/15 bg-white/70 px-6 py-3 text-ink transition hover:border-coral"
          >
            View Pricing
          </Link>
        </div>
      </div>
      <div className="rounded-[2rem] border border-black/10 bg-[linear-gradient(145deg,rgba(255,255,255,0.82),rgba(255,255,255,0.55))] p-8 shadow-xl shadow-coral/10">
        <div className="grid gap-4">
          <MetricCard label="AI Probability" value="72%" tone="coral" />
          <MetricCard label="Plagiarism Score" value="21%" tone="gold" />
          <MetricCard label="Matched Sources" value="3" tone="pine" />
        </div>
      </div>
    </section>
  );
}


function MetricCard({
  label,
  value,
  tone
}: {
  label: string;
  value: string;
  tone: "coral" | "gold" | "pine";
}) {
  const toneMap = {
    coral: "bg-coral/10 text-coral",
    gold: "bg-gold/10 text-gold",
    pine: "bg-pine/10 text-pine"
  };

  return (
    <div className="rounded-3xl border border-black/10 bg-white/70 p-5">
      <div className={`inline-flex rounded-full px-3 py-1 text-xs uppercase ${toneMap[tone]}`}>
        {label}
      </div>
      <div className="mt-4 text-4xl font-semibold text-ink">{value}</div>
    </div>
  );
}
