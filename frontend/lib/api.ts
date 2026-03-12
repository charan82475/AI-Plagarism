const API_BASE_URL =
  process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://localhost:8000/api/v1";

type AuthPayload = {
  email: string;
  password: string;
  full_name?: string;
};

export type AuthResponse = {
  access_token: string;
  email: string;
  user_id: string;
  token_type: string;
};

export type ScanResult = {
  document_id: string;
  title: string;
  word_count: number;
  ai_score: number;
  plagiarism_score: number;
  ai_band: string;
  ai_signals: Array<{
    name: string;
    score: number;
    weight: number;
    detail: string;
  }>;
  summary: string;
  matched_sources: Array<{
    sentence: string;
    source_url: string;
    similarity: number;
    match_type: string;
    source_text: string;
    source_kind: string;
    source_title: string;
    retrieval_method: string;
  }>;
};

export type ScanJob = {
  job_id: string;
  status: string;
  document_id: string | null;
  message: string;
};

export type ScanHistoryItem = {
  document_id: string;
  title: string;
  word_count: number;
  ai_score: number;
  plagiarism_score: number;
  created_at: string;
};

export type CurrentUser = {
  id: string;
  email: string;
  full_name: string;
  plan: string;
  credits: number;
};

export type SimilarDocument = {
  document_id: string;
  title: string;
  similarity: number;
  matched_sentence: string;
  created_at: string;
};

export type Classroom = {
  id: string;
  name: string;
  description: string;
  created_at: string;
};

export type Assignment = {
  id: string;
  classroom_id: string;
  title: string;
  instructions: string;
  created_at: string;
};

export type Submission = {
  id: string;
  assignment_id: string;
  student_name: string;
  student_identifier: string;
  document_id: string;
  created_at: string;
};

export type SubmissionPair = {
  id: string;
  submission_a_id: string;
  submission_b_id: string;
  submission_a_student_name: string;
  submission_b_student_name: string;
  similarity_score: number;
  matched_sentence: string;
  created_at: string;
};

export type AssignmentAnalysisJob = {
  job_id: string;
  assignment_id: string;
  status: string;
  message: string;
};

export type AdminUserSummary = {
  id: string;
  email: string;
  full_name: string;
  plan: string;
  credits: number;
  created_at: string;
};

export type AdminSubscriptionSummary = {
  id: string;
  user_id: string;
  plan_id: string;
  status: string;
  stripe_customer_id: string;
  stripe_subscription_id: string;
  current_period_start: string;
  current_period_end: string;
  created_at: string;
};

export type AdminUsageSummary = {
  id: string;
  user_id: string;
  document_id: string;
  words_used: number;
  entry_type: string;
  created_at: string;
};

export type BillingSummary = {
  plan_id: string;
  plan_name: string;
  credits_remaining: number;
  monthly_credits: number;
  price_inr: number;
  features: string[];
};

async function request<T>(path: string, options: RequestInit): Promise<T> {
  const token =
    typeof window !== "undefined" ? window.localStorage.getItem("veritext_token") : null;
  const isFormData = typeof FormData !== "undefined" && options.body instanceof FormData;

  const response = await fetch(`${API_BASE_URL}${path}`, {
    ...options,
    headers: {
      ...(isFormData ? {} : { "Content-Type": "application/json" }),
      ...(token ? { Authorization: `Bearer ${token}` } : {}),
      ...(options.headers ?? {})
    },
    cache: "no-store"
  });

  if (!response.ok) {
    let detail = `Request failed: ${response.status}`;
    try {
      const payload = (await response.json()) as { detail?: string };
      if (payload?.detail) {
        detail = payload.detail;
      }
    } catch {}
    throw new Error(detail);
  }

  return response.json() as Promise<T>;
}

export async function createScan(payload: { title: string; text: string }) {
  return request<ScanJob>("/scans", {
    method: "POST",
    body: JSON.stringify(payload)
  });
}

export async function getScanJob(jobId: string) {
  return request<ScanJob>(`/scans/jobs/${jobId}`, {
    method: "GET"
  });
}

export async function processScanJob(jobId: string) {
  return request<ScanResult>(`/scans/jobs/${jobId}/process`, {
    method: "POST"
  });
}

export async function listScans() {
  return request<ScanHistoryItem[]>("/scans", {
    method: "GET"
  });
}

export async function login(payload: AuthPayload) {
  return request<AuthResponse>("/auth/login", {
    method: "POST",
    body: JSON.stringify(payload)
  });
}

export async function signup(payload: AuthPayload) {
  return request<AuthResponse>("/auth/signup", {
    method: "POST",
    body: JSON.stringify(payload)
  });
}

export async function getCurrentUser() {
  return request<CurrentUser>("/users/me", {
    method: "GET"
  });
}

export async function getSimilarDocuments(documentId: string) {
  return request<SimilarDocument[]>(`/similarity/${documentId}`, {
    method: "GET"
  });
}

export async function listClassrooms() {
  return request<Classroom[]>("/classrooms", {
    method: "GET"
  });
}

export async function createClassroom(payload: { name: string; description: string }) {
  return request<Classroom>("/classrooms", {
    method: "POST",
    body: JSON.stringify(payload)
  });
}

export async function listAssignments(classroomId: string) {
  return request<Assignment[]>(`/classrooms/${classroomId}/assignments`, {
    method: "GET"
  });
}

export async function createAssignment(
  classroomId: string,
  payload: { title: string; instructions: string }
) {
  return request<Assignment>(`/classrooms/${classroomId}/assignments`, {
    method: "POST",
    body: JSON.stringify(payload)
  });
}

export async function listSubmissions(assignmentId: string) {
  return request<Submission[]>(`/classrooms/assignments/${assignmentId}/submissions`, {
    method: "GET"
  });
}

export async function analyzeAssignmentSimilarity(assignmentId: string) {
  return request<SubmissionPair[]>(`/classrooms/assignments/${assignmentId}/similarity/analyze`, {
    method: "POST"
  });
}

export async function createSubmission(
  assignmentId: string,
  payload: {
    student_name: string;
    student_identifier: string;
    document_id?: string;
    title?: string;
    text?: string;
  }
) {
  return request<Submission>(`/classrooms/assignments/${assignmentId}/submissions`, {
    method: "POST",
    body: JSON.stringify(payload)
  });
}

export async function createBatchSubmissions(
  assignmentId: string,
  payload: {
    submissions: Array<{
      student_name: string;
      student_identifier: string;
      title?: string;
      text?: string;
      document_id?: string;
    }>;
  }
) {
  return request<Submission[]>(`/classrooms/assignments/${assignmentId}/submissions/batch`, {
    method: "POST",
    body: JSON.stringify(payload)
  });
}

export async function createAssignmentAnalysisJob(assignmentId: string) {
  return request<AssignmentAnalysisJob>(`/classrooms/assignments/${assignmentId}/similarity/jobs`, {
    method: "POST"
  });
}

export async function getAssignmentAnalysisJob(assignmentId: string, jobId: string) {
  return request<AssignmentAnalysisJob>(
    `/classrooms/assignments/${assignmentId}/similarity/jobs/${jobId}`,
    {
      method: "GET"
    }
  );
}

export async function processAssignmentAnalysisJob(assignmentId: string, jobId: string) {
  return request<SubmissionPair[]>(
    `/classrooms/assignments/${assignmentId}/similarity/jobs/${jobId}/process`,
    {
      method: "POST"
    }
  );
}

export async function importSubmissionsCsv(assignmentId: string, file: File) {
  const formData = new FormData();
  formData.append("file", file);

  return request<Submission[]>(`/classrooms/assignments/${assignmentId}/submissions/import`, {
    method: "POST",
    body: formData
  });
}

export async function downloadSimilarityReport(assignmentId: string) {
  const token =
    typeof window !== "undefined" ? window.localStorage.getItem("veritext_token") : null;

  const response = await fetch(
    `${API_BASE_URL}/classrooms/assignments/${assignmentId}/similarity/export`,
    {
      method: "GET",
      headers: {
        ...(token ? { Authorization: `Bearer ${token}` } : {})
      },
      cache: "no-store"
    }
  );

  if (!response.ok) {
    throw new Error(`Request failed: ${response.status}`);
  }

  const blob = await response.blob();
  const url = window.URL.createObjectURL(blob);
  const anchor = document.createElement("a");
  anchor.href = url;
  anchor.download = `assignment-${assignmentId}-similarity.csv`;
  anchor.click();
  window.URL.revokeObjectURL(url);
}

export async function getBillingSummary() {
  return request<BillingSummary>("/billing/summary", {
    method: "GET"
  });
}

export async function createCheckoutSession(planId: string) {
  return request<{ checkout_url: string; plan_id: string; subscription_id: string }>(
    "/billing/checkout",
    {
      method: "POST",
      body: JSON.stringify({ plan_id: planId })
    }
  );
}

export async function listAdminUsers() {
  return request<AdminUserSummary[]>("/admin/users", {
    method: "GET"
  });
}

export async function listAdminSubscriptions() {
  return request<AdminSubscriptionSummary[]>("/admin/subscriptions", {
    method: "GET"
  });
}

export async function listAdminUsage() {
  return request<AdminUsageSummary[]>("/admin/usage", {
    method: "GET"
  });
}
