import { useEffect, useState } from "react"
import { Link } from "react-router-dom"
import { getStats, type Stats } from "../lib/api"
import { BookOpen, Building2, Flame, Hash, TrendingUp } from "lucide-react"

export default function HomePage() {
  const [stats, setStats] = useState<Stats | null>(null)

  useEffect(() => {
    getStats().then(setStats).catch(console.error)
  }, [])

  return (
    <div className="space-y-8">
      {/* Hero */}
      <div className="text-center py-12">
        <h1 className="text-4xl font-bold text-gray-900 mb-4">
          InterviewHub
        </h1>
        <p className="text-lg text-gray-600 mb-8">
          从真实面经中积累题库，用 AI 辅导学习
        </p>
        <div className="flex items-center justify-center gap-4">
          <Link
            to="/questions"
            className="px-6 py-3 bg-indigo-600 text-white rounded-lg hover:bg-indigo-700 font-medium"
          >
            浏览题库
          </Link>
          <Link
            to="/extract"
            className="px-6 py-3 border border-gray-300 text-gray-700 rounded-lg hover:bg-gray-50 font-medium"
          >
            提取面经
          </Link>
        </div>
      </div>

      {/* Stats */}
      {stats && (
        <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
          <StatCard
            icon={BookOpen}
            label="总题目数"
            value={stats.total_questions}
            color="indigo"
          />
          <StatCard
            icon={Flame}
            label="高频题目"
            value={stats.high_frequency.length}
            color="orange"
          />
          <StatCard
            icon={Building2}
            label="公司数"
            value={stats.top_companies.length}
            color="green"
          />
          <StatCard
            icon={Hash}
            label="标签数"
            value={stats.top_tags.length}
            color="purple"
          />
        </div>
      )}

      {/* High frequency questions */}
      {stats && stats.high_frequency.length > 0 && (
        <div>
          <h2 className="text-xl font-semibold text-gray-900 mb-4 flex items-center gap-2">
            <TrendingUp className="w-5 h-5 text-orange-500" />
            高频题目
          </h2>
          <div className="space-y-2">
            {stats.high_frequency.slice(0, 5).map((q) => (
              <Link
                key={q.id}
                to={`/questions/${q.id}`}
                className="block p-4 bg-white rounded-lg border border-gray-200 hover:border-indigo-300 hover:shadow-sm transition-all"
              >
                <div className="flex items-start justify-between gap-4">
                  <p className="text-gray-900 font-medium line-clamp-2">{q.question}</p>
                  <span className="shrink-0 px-2 py-0.5 bg-orange-100 text-orange-700 text-xs font-medium rounded">
                    x{q.frequency}
                  </span>
                </div>
                <div className="flex items-center gap-3 mt-2 text-sm text-gray-500">
                  {q.company && <span>{q.company}</span>}
                  <span className="capitalize">{q.type}</span>
                  <span>难度 {"★".repeat(q.difficulty)}</span>
                </div>
              </Link>
            ))}
          </div>
        </div>
      )}

      {/* Top companies */}
      {stats && stats.top_companies.length > 0 && (
        <div>
          <h2 className="text-xl font-semibold text-gray-900 mb-4">热门公司</h2>
          <div className="flex flex-wrap gap-2">
            {stats.top_companies.map((c) => (
              <Link
                key={c.company}
                to={`/questions?company=${encodeURIComponent(c.company)}`}
                className="px-4 py-2 bg-white border border-gray-200 rounded-lg hover:border-indigo-300 hover:bg-indigo-50 transition-colors text-sm"
              >
                {c.company}
                <span className="ml-1.5 text-gray-400">({c.count})</span>
              </Link>
            ))}
          </div>
        </div>
      )}
    </div>
  )
}

function StatCard({
  icon: Icon,
  label,
  value,
  color,
}: {
  icon: React.ElementType
  label: string
  value: number
  color: string
}) {
  const colorClasses: Record<string, string> = {
    indigo: "bg-indigo-50 text-indigo-600",
    orange: "bg-orange-50 text-orange-600",
    green: "bg-green-50 text-green-600",
    purple: "bg-purple-50 text-purple-600",
  }

  return (
    <div className="bg-white rounded-xl border border-gray-200 p-4">
      <div className={`w-10 h-10 rounded-lg ${colorClasses[color]} flex items-center justify-center mb-3`}>
        <Icon className="w-5 h-5" />
      </div>
      <p className="text-2xl font-bold text-gray-900">{value}</p>
      <p className="text-sm text-gray-500">{label}</p>
    </div>
  )
}
