import { useEffect, useState } from "react"
import { useSearchParams } from "react-router-dom"
import { listQuestions, updateQuestion, type Question, type QuestionFilters } from "../lib/api"
import { ChevronLeft, ChevronRight, ChevronDown, ChevronUp, Search, CheckCircle } from "lucide-react"
import Markdown from "../components/Markdown"
import AIPanel from "../components/AIPanel"

const typeLabels: Record<string, string> = {
  theory: "理论",
  coding: "编程",
  system_design: "系统设计",
  behavioral: "行为",
  project: "项目",
  experience: "经验",
}

const statusLabels: Record<string, string> = {
  new: "未学",
  reviewing: "复习中",
  mastered: "已掌握",
}

const statusColors: Record<string, string> = {
  new: "bg-gray-100 text-gray-700",
  reviewing: "bg-yellow-100 text-yellow-700",
  mastered: "bg-green-100 text-green-700",
}

const statusOptions = [
  { value: "new", label: "未学", color: "bg-gray-100 text-gray-700" },
  { value: "reviewing", label: "复习中", color: "bg-yellow-100 text-yellow-700" },
  { value: "mastered", label: "已掌握", color: "bg-green-100 text-green-700" },
]

export default function QuestionsPage() {
  const [searchParams, setSearchParams] = useSearchParams()
  const [questions, setQuestions] = useState<Question[]>([])
  const [total, setTotal] = useState(0)
  const [loading, setLoading] = useState(true)
  const [expandedId, setExpandedId] = useState<number | null>(null)

  const page = Number(searchParams.get("page") || 1)
  const keyword = searchParams.get("keyword") || ""
  const status = searchParams.get("status") || ""
  const type = searchParams.get("type") || ""
  const company = searchParams.get("company") || ""
  const tag = searchParams.get("tag") || ""

  useEffect(() => {
    setLoading(true)
    const filters: QuestionFilters = { page, page_size: 20 }
    if (keyword) filters.keyword = keyword
    if (status) filters.status = status
    if (type) filters.type = type
    if (company) filters.company = company
    if (tag) filters.tag = tag

    listQuestions(filters)
      .then((data) => {
        setQuestions(data.questions)
        setTotal(data.total)
      })
      .catch(console.error)
      .finally(() => setLoading(false))
  }, [page, keyword, status, type, company, tag])

  const totalPages = Math.ceil(total / 20)

  const updateFilter = (key: string, value: string) => {
    const params = new URLSearchParams(searchParams)
    if (value) {
      params.set(key, value)
    } else {
      params.delete(key)
    }
    params.set("page", "1")
    setSearchParams(params)
  }

  const handleStatusChange = async (questionId: number, newStatus: string) => {
    try {
      const updated = await updateQuestion(questionId, { status: newStatus } as any)
      setQuestions(prev => prev.map(q => q.id === questionId ? { ...q, status: updated.status } : q))
    } catch (err) {
      console.error("Failed to update status:", err)
    }
  }

  const toggleExpand = (id: number) => {
    setExpandedId(expandedId === id ? null : id)
  }

  // Limit tags display
  const displayTags = (tags: string[]) => {
    if (tags.length === 0) return null
    const shown = tags.slice(0, 3)
    const remaining = tags.length - 3
    return (
      <span className="text-xs text-gray-400">
        {shown.join(", ")}
        {remaining > 0 && ` +${remaining}`}
      </span>
    )
  }

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-bold text-gray-900">题库</h1>
        <span className="text-sm text-gray-500">共 {total} 道题目</span>
      </div>

      {/* Filters */}
      <div className="bg-white rounded-xl border border-gray-200 p-4 space-y-4">
        <div className="relative">
          <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-5 h-5 text-gray-400" />
          <input
            type="text"
            defaultValue={keyword}
            onChange={(e) => updateFilter("keyword", e.target.value)}
            placeholder="搜索题目..."
            className="w-full pl-10 pr-4 py-2.5 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-indigo-500"
          />
        </div>
        <div className="flex flex-wrap gap-3">
          <select
            value={status}
            onChange={(e) => updateFilter("status", e.target.value)}
            className="px-3 py-1.5 border border-gray-300 rounded-lg text-sm"
          >
            <option value="">全部状态</option>
            <option value="new">未学</option>
            <option value="reviewing">复习中</option>
            <option value="mastered">已掌握</option>
          </select>
          <select
            value={type}
            onChange={(e) => updateFilter("type", e.target.value)}
            className="px-3 py-1.5 border border-gray-300 rounded-lg text-sm"
          >
            <option value="">全部类型</option>
            <option value="theory">理论</option>
            <option value="coding">编程</option>
            <option value="system_design">系统设计</option>
            <option value="behavioral">行为</option>
            <option value="project">项目</option>
            <option value="experience">经验</option>
          </select>
          {company && (
            <span className="flex items-center gap-1 px-3 py-1.5 bg-indigo-50 text-indigo-700 rounded-lg text-sm">
              {company}
              <button onClick={() => updateFilter("company", "")} className="ml-1 hover:text-indigo-900">×</button>
            </span>
          )}
          {tag && (
            <span className="flex items-center gap-1 px-3 py-1.5 bg-purple-50 text-purple-700 rounded-lg text-sm">
              #{tag}
              <button onClick={() => updateFilter("tag", "")} className="ml-1 hover:text-purple-900">×</button>
            </span>
          )}
        </div>
      </div>

      {/* Question list */}
      {loading ? (
        <div className="text-center py-12 text-gray-500">加载中...</div>
      ) : questions.length === 0 ? (
        <div className="text-center py-12 text-gray-500">暂无题目</div>
      ) : (
        <div className="space-y-3">
          {questions.map((q) => (
            <div
              key={q.id}
              className="bg-white rounded-lg border border-gray-200 overflow-hidden transition-all"
            >
              {/* Question header - clickable */}
              <div
                onClick={() => toggleExpand(q.id)}
                className="w-full text-left p-4 hover:bg-gray-50 transition-colors cursor-pointer"
              >
                <div className="flex items-start justify-between gap-4">
                  <p className="text-gray-900 font-medium flex-1">{q.question}</p>
                  <div className="flex items-center gap-2 shrink-0">
                    {q.frequency > 1 && (
                      <span className="px-2 py-0.5 bg-orange-100 text-orange-700 text-xs font-medium rounded">
                        x{q.frequency}
                      </span>
                    )}
                    <span className={`px-2 py-0.5 text-xs font-medium rounded ${statusColors[q.status]}`}>
                      {statusLabels[q.status]}
                    </span>
                    {expandedId === q.id ? (
                      <ChevronUp className="w-5 h-5 text-gray-400" />
                    ) : (
                      <ChevronDown className="w-5 h-5 text-gray-400" />
                    )}
                  </div>
                </div>
                <div className="flex items-center gap-3 mt-2 text-sm text-gray-500">
                  <span className="px-1.5 py-0.5 bg-gray-100 rounded text-xs">
                    {typeLabels[q.type] || q.type}
                  </span>
                  <span>难度 {"★".repeat(q.difficulty)}</span>
                  {q.company && <span>{q.company}</span>}
                  {displayTags(q.tags)}
                </div>
              </div>

              {/* Expanded content */}
              {expandedId === q.id && (
                <div className="border-t border-gray-200">
                  {/* Status toggle */}
                  <div className="px-4 py-3 bg-gray-50 flex items-center gap-2">
                    <span className="text-sm text-gray-500 mr-2">学习状态：</span>
                    {statusOptions.map((opt) => (
                      <button
                        key={opt.value}
                        onClick={(e) => {
                          e.stopPropagation()
                          handleStatusChange(q.id, opt.value)
                        }}
                        className={`flex items-center gap-1 px-3 py-1.5 rounded-lg text-sm font-medium transition-colors ${
                          q.status === opt.value
                            ? opt.color
                            : "bg-white text-gray-400 hover:bg-gray-100 hover:text-gray-600"
                        }`}
                      >
                        {q.status === opt.value && <CheckCircle className="w-3.5 h-3.5" />}
                        {opt.label}
                      </button>
                    ))}
                  </div>

                  {/* Answer */}
                  <div className="p-6">
                    <h3 className="text-lg font-semibold text-gray-900 mb-4">参考答案</h3>
                    {q.answer ? (
                      <Markdown content={q.answer} />
                    ) : (
                      <p className="text-gray-500">暂无答案</p>
                    )}
                  </div>

                  {/* AI Panel */}
                  <div className="border-t border-gray-200">
                    <AIPanel questionId={q.id} questionText={q.question} />
                  </div>
                </div>
              )}
            </div>
          ))}
        </div>
      )}

      {/* Pagination */}
      {totalPages > 1 && (
        <div className="flex items-center justify-center gap-4">
          <button
            onClick={() => updateFilter("page", String(page - 1))}
            disabled={page <= 1}
            className="p-2 rounded-lg hover:bg-gray-100 disabled:opacity-30"
          >
            <ChevronLeft className="w-5 h-5" />
          </button>
          <span className="text-sm text-gray-600">
            第 {page} / {totalPages} 页
          </span>
          <button
            onClick={() => updateFilter("page", String(page + 1))}
            disabled={page >= totalPages}
            className="p-2 rounded-lg hover:bg-gray-100 disabled:opacity-30"
          >
            <ChevronRight className="w-5 h-5" />
          </button>
        </div>
      )}
    </div>
  )
}
