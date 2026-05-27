import { useEffect, useState } from "react"
import { useParams, useNavigate, Link } from "react-router-dom"
import { getQuestion, updateQuestion, deleteQuestion, type Question } from "../lib/api"
import { isAdmin } from "../lib/api"
import { ArrowLeft, Edit3, Trash2, Star, CheckCircle } from "lucide-react"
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

const statusOptions = [
  { value: "new", label: "未学", color: "bg-gray-100 text-gray-700" },
  { value: "reviewing", label: "复习中", color: "bg-yellow-100 text-yellow-700" },
  { value: "mastered", label: "已掌握", color: "bg-green-100 text-green-700" },
]

export default function QuestionDetailPage() {
  const { id } = useParams()
  const navigate = useNavigate()
  const [question, setQuestion] = useState<Question | null>(null)
  const [loading, setLoading] = useState(true)
  const [editing, setEditing] = useState(false)
  const [editAnswer, setEditAnswer] = useState("")

  useEffect(() => {
    if (!id) return
    setLoading(true)
    getQuestion(Number(id))
      .then(setQuestion)
      .catch(() => navigate("/questions"))
      .finally(() => setLoading(false))
  }, [id, navigate])

  const handleStatusChange = async (status: string) => {
    if (!question) return
    const updated = await updateQuestion(question.id, { status } as any)
    setQuestion(updated)
  }

  const handleDelete = async () => {
    if (!question || !confirm("确定删除这道题吗？")) return
    await deleteQuestion(question.id)
    navigate("/questions")
  }

  const handleSaveAnswer = async () => {
    if (!question) return
    const updated = await updateQuestion(question.id, { answer: editAnswer })
    setQuestion(updated)
    setEditing(false)
  }

  if (loading) {
    return <div className="text-center py-12 text-gray-500">加载中...</div>
  }

  if (!question) {
    return <div className="text-center py-12 text-gray-500">题目不存在</div>
  }

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-center gap-4">
        <button
          onClick={() => navigate(-1)}
          className="p-2 hover:bg-gray-100 rounded-lg"
        >
          <ArrowLeft className="w-5 h-5" />
        </button>
        <div className="flex-1">
          <div className="flex items-center gap-2 text-sm text-gray-500 mb-1">
            <Link to="/questions" className="hover:text-indigo-600">题库</Link>
            <span>/</span>
            <span>{typeLabels[question.type]}</span>
            {question.company && (
              <>
                <span>/</span>
                <Link
                  to={`/questions?company=${encodeURIComponent(question.company)}`}
                  className="hover:text-indigo-600"
                >
                  {question.company}
                </Link>
              </>
            )}
          </div>
        </div>
        {isAdmin() && (
          <div className="flex items-center gap-2">
            <button
              onClick={() => { setEditAnswer(question.answer || ""); setEditing(true) }}
              className="p-2 text-gray-500 hover:text-indigo-600 hover:bg-indigo-50 rounded-lg"
            >
              <Edit3 className="w-4 h-4" />
            </button>
            <button
              onClick={handleDelete}
              className="p-2 text-gray-500 hover:text-red-600 hover:bg-red-50 rounded-lg"
            >
              <Trash2 className="w-4 h-4" />
            </button>
          </div>
        )}
      </div>

      {/* Question */}
      <div className="bg-white rounded-xl border border-gray-200 p-6">
        <div className="flex items-center gap-3 mb-4">
          {question.frequency > 1 && (
            <span className="px-2 py-0.5 bg-orange-100 text-orange-700 text-xs font-medium rounded flex items-center gap-1">
              <Star className="w-3 h-3" />
              高频 x{question.frequency}
            </span>
          )}
          <span className="px-2 py-0.5 bg-gray-100 text-gray-700 text-xs font-medium rounded">
            {typeLabels[question.type]}
          </span>
          <span className="text-sm text-gray-500">难度 {"★".repeat(question.difficulty)}</span>
        </div>
        <h1 className="text-xl font-semibold text-gray-900 mb-4">{question.question}</h1>

        {/* Status toggle */}
        <div className="flex items-center gap-2">
          {statusOptions.map((opt) => (
            <button
              key={opt.value}
              onClick={() => handleStatusChange(opt.value)}
              className={`flex items-center gap-1 px-3 py-1.5 rounded-lg text-sm font-medium transition-colors ${
                question.status === opt.value
                  ? opt.color
                  : "bg-gray-50 text-gray-400 hover:bg-gray-100 hover:text-gray-600"
              }`}
            >
              {question.status === opt.value && <CheckCircle className="w-3.5 h-3.5" />}
              {opt.label}
            </button>
          ))}
        </div>

        {/* Tags */}
        {question.tags.length > 0 && (
          <div className="flex flex-wrap gap-2 mt-4">
            {question.tags.map((tag) => (
              <Link
                key={tag}
                to={`/questions?tag=${encodeURIComponent(tag)}`}
                className="px-2 py-0.5 bg-indigo-50 text-indigo-600 text-xs rounded hover:bg-indigo-100"
              >
                #{tag}
              </Link>
            ))}
          </div>
        )}
      </div>

      {/* Answer */}
      <div className="bg-white rounded-xl border border-gray-200 p-6">
        <h2 className="text-lg font-semibold text-gray-900 mb-4">参考答案</h2>
        {editing ? (
          <div className="space-y-4">
            <textarea
              value={editAnswer}
              onChange={(e) => setEditAnswer(e.target.value)}
              className="w-full h-96 px-4 py-3 border border-gray-300 rounded-lg font-mono text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500"
            />
            <div className="flex gap-2">
              <button
                onClick={handleSaveAnswer}
                className="px-4 py-2 bg-indigo-600 text-white rounded-lg hover:bg-indigo-700 text-sm"
              >
                保存
              </button>
              <button
                onClick={() => setEditing(false)}
                className="px-4 py-2 border border-gray-300 text-gray-700 rounded-lg hover:bg-gray-50 text-sm"
              >
                取消
              </button>
            </div>
          </div>
        ) : question.answer ? (
          <Markdown content={question.answer} />
        ) : (
          <p className="text-gray-500">暂无答案</p>
        )}
      </div>

      {/* AI Panel */}
      <AIPanel questionId={question.id} questionText={question.question} />
    </div>
  )
}
