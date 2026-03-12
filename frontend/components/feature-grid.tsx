const features = [
  {
    title: "AI Risk Scoring",
    description: "Blend classifier output, writing-pattern heuristics, and confidence bands into one report."
  },
  {
    title: "Plagiarism Highlights",
    description: "Map suspicious sentences to matched source links with similarity percentages."
  },
  {
    title: "Teacher Workflow",
    description: "Prepare for batch uploads and student-to-student similarity checks from the same dashboard."
  }
];


export function FeatureGrid() {
  return (
    <section className="grid gap-5 md:grid-cols-3">
      {features.map((feature) => (
        <article
          key={feature.title}
          className="rounded-[1.75rem] border border-black/10 bg-white/65 p-6 shadow-lg shadow-black/5"
        >
          <h3 className="font-display text-2xl text-ink">{feature.title}</h3>
          <p className="mt-3 text-sm leading-7 text-ink/75">{feature.description}</p>
        </article>
      ))}
    </section>
  );
}
