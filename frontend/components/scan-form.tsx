"use client";

import { FormEvent, useState } from "react";

import { createScan, processScanJob, type ScanJob, type ScanResult } from "@/lib/api";
import { DocumentSimilarity } from "@/components/document-similarity";


const sampleText =
  "Artificial intelligence is rapidly changing the way students research, write, and submit assignments. Educators need practical tools that help them review content quickly without slowing down their teaching workflow.";


export function ScanForm() {
  const [title, setTitle] = useState("Sample essay");
  const [text, setText] = useState(sampleText);
  const [result, setResult] = useState<ScanResult | null>(null);
  const [job, setJob] = useState<ScanJob | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setLoading(true);
    setError(null);

    try {
      const createdJob = await createScan({ title, text });
      setJob(createdJob);
      const response = await processScanJob(createdJob.job_id);
      setJob({
        ...createdJob,
        status: "completed",
        document_id: response.document_id,
        message: "Scan job completed."
      });
      setResult(response);
    } catch (submissionError) {
      setError(
        submissionError instanceof Error
          ? submissionError.message
          : "Unable to complete the scan."
      );
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="grid gap-6 lg:grid-cols-[1.2fr_0.8fr]">
      <div className="space-y-6">
        <form
          onSubmit={handleSubmit}
          className="rounded-[2rem] border border-black/10 bg-white/70 p-6 shadow-xl shadow-black/5"
        >
          <div className="space-y-2">
            <label className="text-sm text-ink/70" htmlFor="title">
              Document title
            </label>
            <input
              id="title"
              value={title}
              onChange={(event) => setTitle(event.target.value)}
              className="w-full rounded-2xl border border-black/10 bg-white px-4 py-3 outline-none"
            />
          </div>
          <div className="mt-5 space-y-2">
            <label className="text-sm text-ink/70" htmlFor="text">
              Text to analyze
            </label>
            <textarea
              id="text"
              value={text}
              onChange={(event) => setText(event.target.value)}
              rows={14}
              className="w-full rounded-3xl border border-black/10 bg-white px-4 py-4 outline-none"
            />
          </div>
          <button
            type="submit"
            disabled={loading}
            className="mt-5 rounded-full bg-ink px-5 py-3 text-white transition hover:bg-pine disabled:opacity-60"
          >
            {loading ? "Scanning..." : "Run Scan"}
          </button>
          {error ? <p className="mt-3 text-sm text-coral">{error}</p> : null}
        </form>
        <DocumentSimilarity documentId={result?.document_id ?? null} />
      </div>

      <div className="rounded-[2rem] border border-black/10 bg-white/65 p-6">
        <h2 className="font-display text-3xl text-ink">Latest Result</h2>
        {job ? (
          <p className="mt-3 rounded-2xl bg-mist px-4 py-3 text-sm text-ink/75">
            Job {job.job_id.slice(0, 8)} status: {job.status}
          </p>
        ) : null}
        {result ? (
          <div className="mt-5 space-y-4 text-sm text-ink/80">
            <Stat label="AI Probability" value={`${Math.round(result.ai_score * 100)}%`} />
            <Stat label="AI Band" value={result.ai_band} />
            <Stat
              label="Plagiarism Score"
              value={`${Math.round(result.plagiarism_score * 100)}%`}
            />
            <Stat label="Word Count" value={`${result.word_count}`} />
            <p className="rounded-2xl bg-mist px-4 py-3 text-ink/80">{result.summary}</p>
            <div className="space-y-3">
              <div className="font-medium text-ink">AI Signals</div>
              {result.ai_signals.map((signal) => (
                <div key={signal.name} className="rounded-2xl bg-white p-4">
                  <div className="flex items-center justify-between gap-3">
                    <span className="font-medium text-ink">{formatSignalName(signal.name)}</span>
                    <span className="text-ink/70">{Math.round(signal.score * 100)}%</span>
                  </div>
                  <p className="mt-2 text-ink/70">{signal.detail}</p>
                </div>
              ))}
            </div>
            <div className="space-y-3">
              <div className="font-medium text-ink">Matched Sources</div>
              <p className="text-sm text-ink/60">
                Web matches are live candidate source pages. Reference matches are fallback corpus hits only.
              </p>
              {result.matched_sources.map((source) => (
                <div key={`${source.source_url}-${source.sentence}`} className="rounded-2xl bg-white p-4">
                  <p className="text-ink/80">{source.sentence}</p>
                  <div className="mt-2 flex flex-wrap gap-3 text-xs uppercase tracking-[0.18em] text-ink/55">
                    <span>{source.source_kind}</span>
                    <span>{source.match_type}</span>
                    <span>{Math.round(source.similarity * 100)}% similarity</span>
                  </div>
                  {source.source_title ? (
                    <p className="mt-3 font-medium text-ink">{source.source_title}</p>
                  ) : null}
                  <p className="mt-3 rounded-2xl bg-mist px-3 py-3 text-ink/75">
                    {source.source_text}
                  </p>
                  {isExternalSource(source.source_url) ? (
                    <a
                      className="mt-3 block text-coral"
                      href={source.source_url}
                      target="_blank"
                      rel="noreferrer"
                    >
                      {source.source_url}
                    </a>
                  ) : (
                    <p className="mt-3 text-sm text-ink/55">
                      Built-in reference corpus match via {source.retrieval_method}
                    </p>
                  )}
                </div>
              ))}
            </div>
          </div>
        ) : (
          <p className="mt-5 text-sm leading-7 text-ink/70">
            Submit text from the left panel to see AI risk, plagiarism scoring, and source matches.
          </p>
        )}
      </div>
    </div>
  );
}

function formatSignalName(name: string) {
  return name
    .split("_")
    .map((part) => part.charAt(0).toUpperCase() + part.slice(1))
    .join(" ");
}

function isExternalSource(sourceUrl: string) {
  return sourceUrl.startsWith("http://") || sourceUrl.startsWith("https://");
}


function Stat({ label, value }: { label: string; value: string }) {
  return (
    <div className="flex items-center justify-between rounded-2xl bg-mist px-4 py-3">
      <span>{label}</span>
      <span className="font-semibold text-ink">{value}</span>
    </div>
  );
}
