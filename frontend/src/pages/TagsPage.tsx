import { useEffect, useState } from "react"
import { Link } from "react-router-dom"
import { listTags, listCategories, type Tag, type Category } from "../lib/api"
import { Hash, FolderTree } from "lucide-react"

export default function TagsPage() {
  const [tags, setTags] = useState<Tag[]>([])
  const [categories, setCategories] = useState<Category[]>([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    Promise.all([listTags(), listCategories()])
      .then(([t, c]) => {
        setTags(t)
        setCategories(c)
      })
      .catch(console.error)
      .finally(() => setLoading(false))
  }, [])

  if (loading) {
    return <div className="text-center py-12 text-gray-500">加载中...</div>
  }

  return (
    <div className="space-y-8">
      <h1 className="text-2xl font-bold text-gray-900">标签与分类</h1>

      {/* Tags */}
      <div>
        <h2 className="text-lg font-semibold text-gray-900 mb-4 flex items-center gap-2">
          <Hash className="w-5 h-5 text-indigo-600" />
          标签
        </h2>
        {tags.length === 0 ? (
          <p className="text-gray-500">暂无标签</p>
        ) : (
          <div className="flex flex-wrap gap-2">
            {tags.map((tag) => (
              <Link
                key={tag.id}
                to={`/questions?tag=${encodeURIComponent(tag.name)}`}
                className="px-4 py-2 bg-white border border-gray-200 rounded-lg hover:border-indigo-300 hover:bg-indigo-50 transition-colors"
              >
                #{tag.name}
                <span className="ml-1.5 text-gray-400 text-sm">({tag.question_count})</span>
              </Link>
            ))}
          </div>
        )}
      </div>

      {/* Categories */}
      <div>
        <h2 className="text-lg font-semibold text-gray-900 mb-4 flex items-center gap-2">
          <FolderTree className="w-5 h-5 text-green-600" />
          分类
        </h2>
        {categories.length === 0 ? (
          <p className="text-gray-500">暂无分类</p>
        ) : (
          <div className="space-y-2">
            {categories.map((cat) => (
              <CategoryItem key={cat.id} category={cat} depth={0} />
            ))}
          </div>
        )}
      </div>
    </div>
  )
}

function CategoryItem({ category, depth }: { category: Category; depth: number }) {
  return (
    <div>
      <div
        className="flex items-center gap-2 px-4 py-2 bg-white border border-gray-200 rounded-lg hover:bg-gray-50"
        style={{ marginLeft: depth * 24 }}
      >
        <FolderTree className="w-4 h-4 text-gray-400" />
        <span className="flex-1 text-gray-900">{category.name}</span>
        <span className="text-sm text-gray-400">{category.question_count} 题</span>
      </div>
      {category.children.map((child) => (
        <CategoryItem key={child.id} category={child} depth={depth + 1} />
      ))}
    </div>
  )
}
