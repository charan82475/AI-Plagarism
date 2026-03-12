"use client";

import { FormEvent, useEffect, useState } from "react";

import {
  createAssignment,
  createAssignmentAnalysisJob,
  createBatchSubmissions,
  createClassroom,
  createSubmission,
  downloadSimilarityReport,
  getAssignmentAnalysisJob,
  importSubmissionsCsv,
  listAssignments,
  listClassrooms,
  listSubmissions,
  processAssignmentAnalysisJob,
  type AssignmentAnalysisJob,
  type Assignment,
  type Classroom,
  type Submission,
  type SubmissionPair
} from "@/lib/api";


export function ClassroomPanel() {
  const [classrooms, setClassrooms] = useState<Classroom[]>([]);
  const [assignments, setAssignments] = useState<Assignment[]>([]);
  const [submissions, setSubmissions] = useState<Submission[]>([]);
  const [pairs, setPairs] = useState<SubmissionPair[]>([]);
  const [selectedClassroomId, setSelectedClassroomId] = useState<string>("");
  const [selectedAssignmentId, setSelectedAssignmentId] = useState<string>("");
  const [classroomName, setClassroomName] = useState("English 101");
  const [assignmentTitle, setAssignmentTitle] = useState("Essay 1");
  const [studentName, setStudentName] = useState("Student A");
  const [studentText, setStudentText] = useState(
    "Artificial intelligence is changing education by helping teachers review work and giving students new ways to learn."
  );
  const [batchText, setBatchText] = useState(
    "Student B|Artificial intelligence tools help teachers review work more quickly and give students new ways to learn.\nStudent C|Teachers need practical workflows for detecting copied content and collaboration between students."
  );
  const [analysisJob, setAnalysisJob] = useState<AssignmentAnalysisJob | null>(null);
  const [csvFile, setCsvFile] = useState<File | null>(null);
  const [loading, setLoading] = useState(false);
  const [message, setMessage] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    async function loadClassrooms() {
      try {
        setError(null);
        const items = await listClassrooms();
        setClassrooms(items);
        if (items[0]) {
          setSelectedClassroomId(items[0].id);
        }
      } catch (loadError) {
        setError(loadError instanceof Error ? loadError.message : "Unable to load classrooms.");
      }
    }

    void loadClassrooms();
  }, []);

  useEffect(() => {
    async function loadAssignments() {
      if (!selectedClassroomId) {
        setAssignments([]);
        return;
      }

      try {
        setError(null);
        const items = await listAssignments(selectedClassroomId);
        setAssignments(items);
        if (items[0]) {
          setSelectedAssignmentId(items[0].id);
        } else {
          setSelectedAssignmentId("");
        }
      } catch (loadError) {
        setError(loadError instanceof Error ? loadError.message : "Unable to load assignments.");
      }
    }

    void loadAssignments();
  }, [selectedClassroomId]);

  useEffect(() => {
    async function loadSubmissions() {
      if (!selectedAssignmentId) {
        setSubmissions([]);
        setPairs([]);
        return;
      }

      try {
        setError(null);
        const items = await listSubmissions(selectedAssignmentId);
        setSubmissions(items);
      } catch (loadError) {
        setError(loadError instanceof Error ? loadError.message : "Unable to load submissions.");
      }
    }

    void loadSubmissions();
  }, [selectedAssignmentId]);

  async function handleCreateClassroom(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setLoading(true);
    setError(null);
    setMessage(null);
    try {
      const created = await createClassroom({
        name: classroomName,
        description: "Created from the dashboard."
      });
      const items = [created, ...classrooms];
      setClassrooms(items);
      setSelectedClassroomId(created.id);
      setMessage(`Created classroom ${created.name}.`);
    } catch (actionError) {
      setError(actionError instanceof Error ? actionError.message : "Unable to create classroom.");
    } finally {
      setLoading(false);
    }
  }

  async function handleCreateAssignment(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (!selectedClassroomId) {
      return;
    }

    setLoading(true);
    setError(null);
    setMessage(null);
    try {
      const created = await createAssignment(selectedClassroomId, {
        title: assignmentTitle,
        instructions: "Upload student essays and compare for similarity."
      });
      const items = [created, ...assignments];
      setAssignments(items);
      setSelectedAssignmentId(created.id);
      setMessage(`Created assignment ${created.title}.`);
    } catch (actionError) {
      setError(actionError instanceof Error ? actionError.message : "Unable to create assignment.");
    } finally {
      setLoading(false);
    }
  }

  async function handleAnalyze() {
    if (!selectedAssignmentId) {
      return;
    }

    setLoading(true);
    setError(null);
    setMessage(null);
    try {
      const job = await createAssignmentAnalysisJob(selectedAssignmentId);
      setAnalysisJob(job);
      const response = await processAssignmentAnalysisJob(selectedAssignmentId, job.job_id);
      const latestJob = await getAssignmentAnalysisJob(selectedAssignmentId, job.job_id);
      setAnalysisJob(latestJob);
      setPairs(response);
      setMessage(`Analysis completed with ${response.length} flagged pairs.`);
    } catch (actionError) {
      setError(
        actionError instanceof Error
          ? actionError.message
          : "Unable to analyze assignment similarity."
      );
    } finally {
      setLoading(false);
    }
  }

  async function handleCreateSubmission(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (!selectedAssignmentId) {
      return;
    }

    setLoading(true);
    setError(null);
    setMessage(null);
    try {
      const created = await createSubmission(selectedAssignmentId, {
        student_name: studentName,
        student_identifier: studentName.toLowerCase().replace(/\s+/g, "-"),
        title: `${studentName} submission`,
        text: studentText
      });
      setSubmissions([created, ...submissions]);
      setMessage(`Saved submission for ${created.student_name}.`);
    } catch (actionError) {
      setError(actionError instanceof Error ? actionError.message : "Unable to create submission.");
    } finally {
      setLoading(false);
    }
  }

  async function handleBatchCreate(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (!selectedAssignmentId) {
      return;
    }

    const parsed = batchText
      .split("\n")
      .map((line) => line.trim())
      .filter(Boolean)
      .map((line) => {
        const [name, ...rest] = line.split("|");
        const text = rest.join("|").trim();
        return {
          student_name: name.trim(),
          student_identifier: name.trim().toLowerCase().replace(/\s+/g, "-"),
          title: `${name.trim()} submission`,
          text
        };
      })
      .filter((item) => item.student_name && item.text);

    setLoading(true);
    setError(null);
    setMessage(null);
    try {
      const created = await createBatchSubmissions(selectedAssignmentId, {
        submissions: parsed
      });
      setSubmissions([...created, ...submissions]);
      setMessage(`Imported ${created.length} pasted submissions.`);
    } catch (actionError) {
      setError(
        actionError instanceof Error
          ? actionError.message
          : "Unable to create batch submissions."
      );
    } finally {
      setLoading(false);
    }
  }

  async function handleCsvImport(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (!selectedAssignmentId || !csvFile) {
      return;
    }

    setLoading(true);
    setError(null);
    setMessage(null);
    try {
      const created = await importSubmissionsCsv(selectedAssignmentId, csvFile);
      setSubmissions([...created, ...submissions]);
      setCsvFile(null);
      setMessage(`Imported ${created.length} submissions from CSV.`);
    } catch (actionError) {
      setError(
        actionError instanceof Error
          ? actionError.message
          : "Unable to import CSV submissions."
      );
    } finally {
      setLoading(false);
    }
  }

  async function handleDownloadReport() {
    if (!selectedAssignmentId) {
      return;
    }

    setLoading(true);
    setError(null);
    setMessage(null);
    try {
      await downloadSimilarityReport(selectedAssignmentId);
      setMessage("Similarity report downloaded.");
    } catch (actionError) {
      setError(
        actionError instanceof Error
          ? actionError.message
          : "Unable to download similarity report."
      );
    } finally {
      setLoading(false);
    }
  }

  function handleDownloadTemplate() {
    const csv = [
      "student_name,student_identifier,title,text,document_id",
      '"Student A",student-a,"Student A submission","Paste essay text here",',
      '"Student B",student-b,"Student B submission","Paste another essay here",'
    ].join("\n");
    const blob = new Blob([csv], { type: "text/csv" });
    const url = window.URL.createObjectURL(blob);
    const anchor = document.createElement("a");
    anchor.href = url;
    anchor.download = "submission-template.csv";
    anchor.click();
    window.URL.revokeObjectURL(url);
  }

  return (
    <section className="grid gap-6 xl:grid-cols-[0.9fr_1.1fr]">
      <div className="space-y-6">
        {message ? (
          <div className="rounded-2xl border border-pine/20 bg-pine/10 px-4 py-3 text-sm text-pine">
            {message}
          </div>
        ) : null}
        {error ? (
          <div className="rounded-2xl border border-coral/20 bg-coral/10 px-4 py-3 text-sm text-coral">
            {error}
          </div>
        ) : null}
        <form onSubmit={handleCreateClassroom} className="rounded-[2rem] border border-black/10 bg-white/65 p-6">
          <h2 className="font-display text-3xl text-ink">Classrooms</h2>
          <input
            value={classroomName}
            onChange={(event) => setClassroomName(event.target.value)}
            className="mt-4 w-full rounded-2xl border border-black/10 bg-white px-4 py-3 outline-none"
            placeholder="Classroom name"
          />
          <button className="mt-4 rounded-full bg-ink px-5 py-3 text-white disabled:opacity-60" type="submit" disabled={loading}>
            Create Classroom
          </button>
          <div className="mt-5 space-y-3">
            {classrooms.map((item) => (
              <button
                key={item.id}
                type="button"
                onClick={() => setSelectedClassroomId(item.id)}
                className={`block w-full rounded-2xl px-4 py-3 text-left ${
                  selectedClassroomId === item.id ? "bg-ink text-white" : "bg-mist text-ink"
                }`}
              >
                {item.name}
              </button>
            ))}
          </div>
        </form>

        <form onSubmit={handleCreateAssignment} className="rounded-[2rem] border border-black/10 bg-white/65 p-6">
          <h2 className="font-display text-3xl text-ink">Assignments</h2>
          <input
            value={assignmentTitle}
            onChange={(event) => setAssignmentTitle(event.target.value)}
            className="mt-4 w-full rounded-2xl border border-black/10 bg-white px-4 py-3 outline-none"
            placeholder="Assignment title"
          />
          <button className="mt-4 rounded-full bg-ink px-5 py-3 text-white disabled:opacity-60" type="submit" disabled={loading}>
            Create Assignment
          </button>
          <div className="mt-5 space-y-3">
            {assignments.map((item) => (
              <button
                key={item.id}
                type="button"
                onClick={() => setSelectedAssignmentId(item.id)}
                className={`block w-full rounded-2xl px-4 py-3 text-left ${
                  selectedAssignmentId === item.id ? "bg-pine text-white" : "bg-mist text-ink"
                }`}
              >
                {item.title}
              </button>
            ))}
          </div>
        </form>

        <form onSubmit={handleCreateSubmission} className="rounded-[2rem] border border-black/10 bg-white/65 p-6">
          <h2 className="font-display text-3xl text-ink">Add Submission</h2>
          <input
            value={studentName}
            onChange={(event) => setStudentName(event.target.value)}
            className="mt-4 w-full rounded-2xl border border-black/10 bg-white px-4 py-3 outline-none"
            placeholder="Student name"
          />
          <textarea
            value={studentText}
            onChange={(event) => setStudentText(event.target.value)}
            rows={8}
            className="mt-4 w-full rounded-3xl border border-black/10 bg-white px-4 py-4 outline-none"
            placeholder="Paste student submission text"
          />
          <button className="mt-4 rounded-full bg-ink px-5 py-3 text-white disabled:opacity-60" type="submit" disabled={loading}>
            Save Submission
          </button>
        </form>

        <form onSubmit={handleBatchCreate} className="rounded-[2rem] border border-black/10 bg-white/65 p-6">
          <h2 className="font-display text-3xl text-ink">Batch Paste</h2>
          <p className="mt-3 text-sm leading-7 text-ink/70">
            Use one line per student in the format `Student Name|Submission text`.
          </p>
          <textarea
            value={batchText}
            onChange={(event) => setBatchText(event.target.value)}
            rows={8}
            className="mt-4 w-full rounded-3xl border border-black/10 bg-white px-4 py-4 outline-none"
          />
          <button className="mt-4 rounded-full bg-pine px-5 py-3 text-white disabled:opacity-60" type="submit" disabled={loading}>
            Create Batch Submissions
          </button>
        </form>

        <form onSubmit={handleCsvImport} className="rounded-[2rem] border border-black/10 bg-white/65 p-6">
          <h2 className="font-display text-3xl text-ink">CSV Import</h2>
          <p className="mt-3 text-sm leading-7 text-ink/70">
            Upload a UTF-8 CSV with `student_name`, plus either `text` or `document_id`.
          </p>
          <input
            type="file"
            accept=".csv,text/csv"
            onChange={(event) => setCsvFile(event.target.files?.[0] ?? null)}
            className="mt-4 block w-full text-sm text-ink/70"
          />
          <div className="mt-4 flex flex-wrap gap-3">
            <button className="rounded-full bg-gold px-5 py-3 text-white disabled:opacity-60" type="submit" disabled={loading}>
              Import CSV
            </button>
            <button
              className="rounded-full border border-ink/15 bg-white px-5 py-3 text-ink"
              type="button"
              onClick={handleDownloadTemplate}
            >
              Download Template
            </button>
          </div>
        </form>
      </div>

      <div className="space-y-6">
        <section className="rounded-[2rem] border border-black/10 bg-white/65 p-6">
          <div className="flex items-center justify-between gap-4">
            <h2 className="font-display text-3xl text-ink">Submission Similarity</h2>
            <div className="flex flex-wrap gap-3">
              <button
                type="button"
                onClick={handleAnalyze}
                className="rounded-full bg-coral px-5 py-3 text-white disabled:opacity-60"
                disabled={loading}
              >
                Analyze Assignment
              </button>
              <button
                type="button"
                onClick={handleDownloadReport}
                className="rounded-full bg-ink px-5 py-3 text-white disabled:opacity-60"
                disabled={loading}
              >
                Download Report
              </button>
            </div>
          </div>
          <p className="mt-3 text-sm leading-7 text-ink/70">
            Add student submissions directly from this panel, then run assignment analysis to detect
            high-overlap pairs.
          </p>
          {analysisJob ? (
            <p className="mt-3 rounded-2xl bg-mist px-4 py-3 text-sm text-ink/75">
              Analysis job {analysisJob.job_id.slice(0, 8)} status: {analysisJob.status}
            </p>
          ) : null}
          <div className="mt-5 grid gap-4 md:grid-cols-2">
            <div className="rounded-3xl bg-mist p-4">
              <div className="text-sm uppercase tracking-[0.18em] text-ink/50">Submissions</div>
              <div className="mt-3 text-4xl text-ink">{submissions.length}</div>
            </div>
            <div className="rounded-3xl bg-mist p-4">
              <div className="text-sm uppercase tracking-[0.18em] text-ink/50">Flagged Pairs</div>
              <div className="mt-3 text-4xl text-ink">{pairs.length}</div>
            </div>
          </div>
        </section>

        <section className="rounded-[2rem] border border-black/10 bg-white/65 p-6">
          <h2 className="font-display text-3xl text-ink">Submissions</h2>
          {submissions.length ? (
            <div className="mt-5 space-y-3">
              {submissions.map((submission) => (
                <article key={submission.id} className="rounded-3xl bg-mist px-4 py-4 text-sm">
                  <div className="flex items-center justify-between gap-3">
                    <div className="font-medium text-ink">{submission.student_name}</div>
                    <div className="text-ink/60">{submission.student_identifier || "manual"}</div>
                  </div>
                  <div className="mt-3 text-xs uppercase tracking-[0.18em] text-ink/50">
                    Document {submission.document_id.slice(0, 8)}
                  </div>
                </article>
              ))}
            </div>
          ) : (
            <p className="mt-5 text-sm leading-7 text-ink/70">
              No submissions yet. Add student work to this assignment to start similarity analysis.
            </p>
          )}
        </section>

        <section className="rounded-[2rem] border border-black/10 bg-white/65 p-6">
          <h2 className="font-display text-3xl text-ink">Similarity Pairs</h2>
          {pairs.length ? (
            <div className="mt-5 space-y-3">
              {pairs.map((pair) => (
                <article key={pair.id} className="rounded-3xl bg-mist px-4 py-4 text-sm">
                  <div className="flex items-center justify-between gap-3">
                    <div className="font-medium text-ink">
                      {pair.submission_a_student_name} vs {pair.submission_b_student_name}
                    </div>
                    <div className="text-ink/60">{Math.round(pair.similarity_score * 100)}%</div>
                  </div>
                  <p className="mt-3 text-ink/75">{pair.matched_sentence}</p>
                </article>
              ))}
            </div>
          ) : (
            <p className="mt-5 text-sm leading-7 text-ink/70">
              No similarity pairs yet. Create assignments, add submissions, then run analysis.
            </p>
          )}
        </section>
      </div>
    </section>
  );
}
