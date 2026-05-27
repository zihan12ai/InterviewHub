const BASE = "/api"

function getToken(): string | null {
  return localStorage.getItem("token")
}

async function request<T>(path: string, options: RequestInit = {}): Promise<T> {
  const token = getToken()
  const headers: Record<string, string> = {
    "Content-Type": "application/json",
    ...(options.headers as Record<string, string>),
  }
  if (token) {
    headers["Authorization"] = `Bearer ${token}`
  }

  const resp = await fetch(`${BASE}${path}`, { ...options, headers })

  if (!resp.ok) {
    const error = await resp.json().catch(() => ({ detail: "Request failed" }))
    throw new Error(error.detail || `HTTP ${resp.status}`)
  }

  return resp.json()
}

// ── Auth ────────────────────────────────────────────────────────────────

export async function login(password: string) {
  const data = await request<{ token: string; is_admin: boolean }>("/auth/login", {
    method: "POST",
    body: JSON.stringify({ password }),
  })
  localStorage.setItem("token", data.token)
  localStorage.setItem("is_admin", String(data.is_admin))
  return data
}

export function logout() {
  localStorage.removeItem("token")
  localStorage.removeItem("is_admin")
}

export function isLoggedIn(): boolean {
  return !!getToken()
}

export function isAdmin(): boolean {
  return localStorage.getItem("is_admin") === "true"
}

// ── Questions ───────────────────────────────────────────────────────────

export interface Question {
  id: number
  question: string
  answer: string | null
  type: string
  difficulty: number
  company: string | null
  role: string | null
  frequency: number
  status: string
  tags: string[]
  source_text: string | null
  created_at: string
  updated_at: string
}

export interface QuestionListResponse {
  questions: Question[]
  total: number
  page: number
  page_size: number
}

export interface QuestionFilters {
  keyword?: string
  status?: string
  type?: string
  difficulty?: number
  company?: string
  tag?: string
  min_frequency?: number
  page?: number
  page_size?: number
}

export async function listQuestions(filters: QuestionFilters = {}): Promise<QuestionListResponse> {
  const params = new URLSearchParams()
  for (const [key, val] of Object.entries(filters)) {
    if (val !== undefined && val !== null && val !== "") {
      params.set(key, String(val))
    }
  }
  return request(`/questions?${params}`)
}

export async function getQuestion(id: number): Promise<Question> {
  return request(`/questions/${id}`)
}

export async function createQuestion(data: {
  question: string
  answer?: string
  type?: string
  difficulty?: number
  company?: string
  role?: string
  tags?: string[]
}): Promise<Question> {
  return request("/questions", {
    method: "POST",
    body: JSON.stringify(data),
  })
}

export async function updateQuestion(id: number, data: Partial<Question>): Promise<Question> {
  return request(`/questions/${id}`, {
    method: "PUT",
    body: JSON.stringify(data),
  })
}

export async function deleteQuestion(id: number): Promise<void> {
  await request(`/questions/${id}`, { method: "DELETE" })
}

// ── Extract ─────────────────────────────────────────────────────────────

export interface ExtractResult {
  questions_found: number
  questions_new: number
  questions_updated: number
  questions: Question[]
}

export async function extractQuestions(text: string, company?: string, role?: string): Promise<ExtractResult> {
  return request("/extract", {
    method: "POST",
    body: JSON.stringify({ text, company, role }),
  })
}

// ── Categories ──────────────────────────────────────────────────────────

export interface Category {
  id: number
  name: string
  parent_id: number | null
  children: Category[]
  question_count: number
}

export async function listCategories(): Promise<Category[]> {
  return request("/categories")
}

export async function createCategory(name: string, parent_id?: number): Promise<Category> {
  return request("/categories", {
    method: "POST",
    body: JSON.stringify({ name, parent_id }),
  })
}

export async function updateCategory(id: number, data: { name?: string; parent_id?: number }): Promise<void> {
  await request(`/categories/${id}`, {
    method: "PUT",
    body: JSON.stringify(data),
  })
}

export async function deleteCategory(id: number): Promise<void> {
  await request(`/categories/${id}`, { method: "DELETE" })
}

// ── Tags ────────────────────────────────────────────────────────────────

export interface Tag {
  id: number
  name: string
  question_count: number
}

export async function listTags(): Promise<Tag[]> {
  return request("/tags")
}

// ── Stats ───────────────────────────────────────────────────────────────

export interface Stats {
  total_questions: number
  by_status: Record<string, number>
  by_type: Record<string, number>
  by_difficulty: Record<string, number>
  top_companies: { company: string; count: number }[]
  top_tags: { tag: string; count: number }[]
  high_frequency: Question[]
}

export async function getStats(): Promise<Stats> {
  return request("/questions/stats")
}

// ── Chat (streaming) ────────────────────────────────────────────────────

export async function* chatStream(
  message: string,
  action?: string,
  questionId?: number,
  history: { role: string; content: string }[] = [],
): AsyncGenerator<string> {
  const token = getToken()
  const params = new URLSearchParams()
  if (questionId) params.set("question_id", String(questionId))

  const resp = await fetch(`${BASE}/chat/stream?${params}`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
      ...(token ? { Authorization: `Bearer ${token}` } : {}),
    },
    body: JSON.stringify({ message, action, history }),
  })

  if (!resp.ok) {
    throw new Error("Chat request failed")
  }

  const reader = resp.body!.getReader()
  const decoder = new TextDecoder()
  let buffer = ""

  while (true) {
    const { done, value } = await reader.read()
    if (done) break

    buffer += decoder.decode(value, { stream: true })
    const lines = buffer.split("\n")
    buffer = lines.pop() || ""

    for (const line of lines) {
      if (line.startsWith("data: ")) {
        const data = line.slice(6)
        if (data.trim() === "[DONE]") return
        yield data
      }
    }
  }
}
