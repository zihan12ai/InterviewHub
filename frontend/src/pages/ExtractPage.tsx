import { useState } from "react"
import { extractQuestions, type ExtractResult } from "../lib/api"
import { Loader2, Sparkles, CheckCircle, AlertCircle } from "lucide-react"
import { Link } from "react-router-dom"

export default function ExtractPage() {
  const [text, setText] = useState("")
  const [company, setCompany] = useState("")
  const [role, setRole] = useState("")
  const [loading, setLoading] = useState(false)
  const [result, setResult] = useState<ExtractResult | null>(null)
  const [error, setError] = useState("")

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    if (!text.trim()) return

    setLoading(true)
    setError("")
    setResult(null)

    try {
      const data = await extractQuestions(text, company || undefined, role || undefined)
      setResult(data)
    } catch (err: any) {
      setError(err.message || "提取失败")
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="max-w-3xl mx-auto space-y-6">
      <h1 className="text-2xl font-bold text-gray-900">提取面经</h1>

      <form onSubmit={handleSubmit} className="bg-white rounded-xl border border-gray-200 p-6 space-y-4">
        <div className="grid grid-cols-2 gap-4">
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">公司（可选）</label>
            <input
              value={company}
              onChange={(e) => setCompany(e.target.value)}
              placeholder="如：字节跳动"
              className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-indigo-500"
            />
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">岗位（可选）</label>
            <input
              value={role}
              onChange={(e) => setRole(e.target.value)}
              placeholder="如：前端开发"
              className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-indigo-500"
            />
          </div>
        </div>

        <div>
          <label className="block text-sm font-medium text-gray-700 mb-1">面经文本</label>
          <textarea
            value={text}
            onChange={(e) => setText(e.target.value)}
            placeholder="粘贴面经内容..."
            rows={12}
            className="w-full px-4 py-3 border border-gray-300 rounded-lg font-mono text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500"
          />
        </div>

        <button
          type="submit"
          disabled={loading || !text.trim()}
          className="flex items-center gap-2 px-6 py-2.5 bg-indigo-600 text-white rounded-lg hover:bg-indigo-700 disabled:opacity-50"
        >
          {loading ? (
            <>
              <Loader2 className="w-4 h-4 animate-spin" />
              提取中...
            </>
          ) : (
            <>
              <Sparkles className="w-4 h-4" />
              提取题目
            </>
          )}
        </button>
      </form>

      {error && (
        <div className="flex items-center gap-2 p-4 bg-red-50 text-red-700 rounded-lg">
          <AlertCircle className="w-5 h-5 shrink-0" />
          {error}
        </div>
      )}

      {result && (
        <div className="bg-white rounded-xl border border-gray-200 p-6 space-y-4">
          <div className="flex items-center gap-2 text-green-700">
            <CheckCircle className="w-5 h-5" />
            <span className="font-medium">提取完成</span>
          </div>

          <div className="grid grid-cols-3 gap-4 text-center">
            <div className="bg-gray-50 rounded-lg p-3">
              <p className="text-2xl font-bold text-gray-900">{result.questions_found}</p>
              <p className="text-sm text-gray-500">发现题目</p>
            </div>
            <div className="bg-green-50 rounded-lg p-3">
              <p className="text-2xl font-bold text-green-700">{result.questions_new}</p>
              <p className="text-sm text-green-600">新增</p>
            </div>
            <div className="bg-blue-50 rounded-lg p-3">
              <p className="text-2xl font-bold text-blue-700">{result.questions_updated}</p>
              <p className="text-sm text-blue-600">更新频率</p>
            </div>
          </div>

          <div className="space-y-2">
            {result.questions.map((q) => (
              <Link
                key={q.id}
                to={`/questions/${q.id}`}
                className="block p-3 border border-gray-100 rounded-lg hover:bg-gray-50 transition-colors"
              >
                <p className="text-gray-900 text-sm">{q.question}</p>
                <div className="flex items-center gap-2 mt-1 text-xs text-gray-500">
                  <span>{q.type}</span>
                  <span>难度 {"★".repeat(q.difficulty)}</span>
                  {q.frequency > 1 && <span className="text-orange-600">x{q.frequency}</span>}
                </div>
              </Link>
            ))}
          </div>
        </div>
      )}
    </div>
  )
}
