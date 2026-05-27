import { useState, useRef, useEffect } from "react"
import { chatStream } from "../lib/api"
import { Brain, Send, Sparkles, BookOpen, Lightbulb, MessageCircle, Zap } from "lucide-react"
import Markdown from "./Markdown"

interface Message {
  role: "user" | "assistant"
  content: string
}

const quickActions = [
  { id: "analyze", label: "分析考点", icon: Sparkles, color: "text-purple-600 bg-purple-50 hover:bg-purple-100" },
  { id: "explain", label: "解释知识", icon: BookOpen, color: "text-blue-600 bg-blue-50 hover:bg-blue-100" },
  { id: "optimize", label: "优化答案", icon: Zap, color: "text-green-600 bg-green-50 hover:bg-green-100" },
  { id: "followup", label: "预测追问", icon: MessageCircle, color: "text-orange-600 bg-orange-50 hover:bg-orange-100" },
  { id: "practice", label: "模拟面试", icon: Lightbulb, color: "text-red-600 bg-red-50 hover:bg-red-100" },
]

export default function AIPanel({ questionId, questionText: _questionText }: { questionId: number; questionText: string }) {
  const [messages, setMessages] = useState<Message[]>([])
  const [input, setInput] = useState("")
  const [loading, setLoading] = useState(false)
  const messagesEndRef = useRef<HTMLDivElement>(null)

  useEffect(() => {
    // Only scroll when there are messages (not on initial mount)
    if (messages.length > 0) {
      messagesEndRef.current?.scrollIntoView({ behavior: "smooth", block: "nearest" })
    }
  }, [messages])

  const sendMessage = async (text: string, action?: string) => {
    if (!text.trim() && !action) return
    setLoading(true)

    const userMsg = text.trim() || quickActions.find((a) => a.id === action)?.label || ""
    setMessages((prev) => [...prev, { role: "user", content: userMsg }])
    setInput("")

    try {
      let reply = ""
      setMessages((prev) => [...prev, { role: "assistant", content: "" }])

      const history = messages.map((m) => ({ role: m.role, content: m.content }))

      for await (const chunk of chatStream(text || userMsg, action, questionId, history)) {
        reply += chunk
        setMessages((prev) => {
          const updated = [...prev]
          updated[updated.length - 1] = { role: "assistant", content: reply }
          return updated
        })
      }
    } catch (err) {
      setMessages((prev) => {
        const updated = [...prev]
        updated[updated.length - 1] = {
          role: "assistant",
          content: "请求失败，请检查 API 配置。",
        }
        return updated
      })
    } finally {
      setLoading(false)
    }
  }

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault()
    sendMessage(input)
  }

  return (
    <div className="bg-white rounded-xl border border-gray-200 overflow-hidden">
      <div className="flex items-center gap-2 px-6 py-4 border-b border-gray-200">
        <Brain className="w-5 h-5 text-indigo-600" />
        <h2 className="text-lg font-semibold text-gray-900">AI 辅导</h2>
      </div>

      {/* Messages */}
      <div className="h-96 overflow-y-auto p-6 space-y-4">
        {messages.length === 0 && (
          <div className="text-center text-gray-400 py-8">
            <Brain className="w-12 h-12 mx-auto mb-3 text-gray-300" />
            <p>选择一个操作或直接提问</p>
          </div>
        )}
        {messages.map((msg, i) => (
          <div
            key={i}
            className={`flex ${msg.role === "user" ? "justify-end" : "justify-start"}`}
          >
            <div
              className={`max-w-[80%] rounded-xl px-4 py-3 ${
                msg.role === "user"
                  ? "bg-indigo-600 text-white"
                  : "bg-gray-100 text-gray-900"
              }`}
            >
              {msg.role === "assistant" ? (
                <Markdown content={msg.content || "..."} />
              ) : (
                <p className="text-sm">{msg.content}</p>
              )}
            </div>
          </div>
        ))}
        <div ref={messagesEndRef} />
      </div>

      {/* Quick actions */}
      <div className="px-6 py-3 border-t border-gray-100 flex flex-wrap gap-2">
        {quickActions.map((action) => {
          const Icon = action.icon
          return (
            <button
              key={action.id}
              onClick={() => sendMessage("", action.id)}
              disabled={loading}
              className={`flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-xs font-medium transition-colors disabled:opacity-50 ${action.color}`}
            >
              <Icon className="w-3.5 h-3.5" />
              {action.label}
            </button>
          )
        })}
      </div>

      {/* Input */}
      <form onSubmit={handleSubmit} className="px-6 py-4 border-t border-gray-200 flex gap-3">
        <input
          value={input}
          onChange={(e) => setInput(e.target.value)}
          placeholder="输入你的问题..."
          disabled={loading}
          className="flex-1 px-4 py-2.5 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-indigo-500 disabled:opacity-50"
        />
        <button
          type="submit"
          disabled={loading || !input.trim()}
          className="px-4 py-2.5 bg-indigo-600 text-white rounded-lg hover:bg-indigo-700 disabled:opacity-50"
        >
          <Send className="w-4 h-4" />
        </button>
      </form>
    </div>
  )
}
