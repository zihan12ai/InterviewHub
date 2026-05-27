"""Seed script to populate the database with sample questions."""

import sys
sys.path.insert(0, ".")

from backend.db import Database
from backend.models import QuestionCreate, QuestionType, Difficulty

db = Database("data/interview.db")

questions = [
    {
        "question": "请解释一下 React 的 useEffect 和 useLayoutEffect 的区别",
        "answer": "## 核心区别\n\n**useEffect**\n- 在浏览器完成布局和绘制后执行\n- 不会阻塞视觉更新\n- 适用于大多数副作用（数据获取、订阅等）\n\n**useLayoutEffect**\n- 在 DOM 更新后同步执行\n- 会阻塞视觉更新\n- 适用于需要读取 DOM 布局的场景（如滚动位置）\n\n## 使用建议\n\n```javascript\n// 大多数情况用 useEffect\nuseEffect(() => {\n  fetchData();\n}, []);\n\n// 需要同步测量 DOM 时用 useLayoutEffect\nuseLayoutEffect(() => {\n  const rect = ref.current.getBoundingClientRect();\n  setHeight(rect.height);\n}, []);\n```",
        "type": "theory",
        "difficulty": 2,
        "company": "字节跳动",
        "role": "前端开发",
        "tags": ["React", "Hooks"],
    },
    {
        "question": "什么是闭包？请举例说明闭包的应用场景",
        "answer": "## 定义\n\n闭包是指函数能够记住并访问它的词法作用域，即使函数在其词法作用域之外执行。\n\n## 示例\n\n```javascript\nfunction createCounter() {\n  let count = 0;\n  return {\n    increment: () => ++count,\n    getCount: () => count,\n  };\n}\n\nconst counter = createCounter();\ncounter.increment();\ncounter.increment();\nconsole.log(counter.getCount()); // 2\n```\n\n## 应用场景\n\n1. **数据封装**：实现私有变量\n2. **函数工厂**：创建定制化函数\n3. **回调函数**：保持外部变量引用\n4. **模块模式**：模拟类的私有方法\n5. **防抖节流**：保存定时器状态",
        "type": "theory",
        "difficulty": 1,
        "company": "阿里巴巴",
        "role": "前端开发",
        "tags": ["JavaScript", "基础"],
    },
    {
        "question": "实现一个深拷贝函数，需要处理循环引用",
        "answer": "## 实现\n\n```javascript\nfunction deepClone(obj, cache = new WeakMap()) {\n  // 基本类型直接返回\n  if (obj === null || typeof obj !== 'object') {\n    return obj;\n  }\n\n  // 处理循环引用\n  if (cache.has(obj)) {\n    return cache.get(obj);\n  }\n\n  // 处理特殊对象\n  if (obj instanceof Date) return new Date(obj);\n  if (obj instanceof RegExp) return new RegExp(obj);\n\n  // 处理数组和对象\n  const clone = Array.isArray(obj) ? [] : {};\n  cache.set(obj, clone);\n\n  for (const key of Reflect.ownKeys(obj)) {\n    clone[key] = deepClone(obj[key], cache);\n  }\n\n  return clone;\n}\n```\n\n## 关键点\n\n1. 使用 WeakMap 处理循环引用\n2. 用 Reflect.ownKeys 获取 Symbol 属性\n3. 处理 Date、RegExp 等特殊对象\n4. 递归处理嵌套对象",
        "type": "coding",
        "difficulty": 2,
        "company": "美团",
        "role": "前端开发",
        "tags": ["JavaScript", "手写题"],
    },
    {
        "question": "请解释 TCP 三次握手和四次挥手的过程",
        "answer": "## 三次握手\n\n```\n客户端          服务器\n  |--- SYN --->|    (1) 客户端发送 SYN\n  |<-- SYN+ACK--|    (2) 服务器回复 SYN+ACK\n  |--- ACK --->|    (3) 客户端发送 ACK\n```\n\n**为什么需要三次？**\n- 防止历史连接的初始化\n- 同步双方的初始序列号\n\n## 四次挥手\n\n```\n客户端          服务器\n  |--- FIN --->|    (1) 客户端发送 FIN\n  |<-- ACK ----|    (2) 服务器回复 ACK\n  |<-- FIN ----|    (3) 服务器发送 FIN\n  |--- ACK --->|    (4) 客户端回复 ACK\n```\n\n**为什么需要四次？**\n- TCP 是全双工，需要双向关闭\n- 服务器可能还有数据要发送\n\n## TIME_WAIT\n\n客户端最后等待 2MSL（最大段生命周期），确保服务器收到最后的 ACK。",
        "type": "theory",
        "difficulty": 2,
        "company": "腾讯",
        "role": "后端开发",
        "tags": ["网络", "TCP"],
    },
    {
        "question": "设计一个短链接系统",
        "answer": "## 需求分析\n\n- 输入长 URL，生成短链接\n- 访问短链接，重定向到原 URL\n- 高并发读，低并发写\n\n## 架构设计\n\n```\n用户 --> Nginx --> 应用服务器 --> Redis (缓存)\n                           --> MySQL (持久化)\n```\n\n## 短码生成方案\n\n### 方案一：哈希 + 截取\n```python\nimport hashlib\n\ndef generate_short_url(long_url):\n    hash_val = hashlib.md5(long_url.encode()).hexdigest()\n    return hash_val[:6]  # 62^6 ≈ 568亿种组合\n```\n\n### 方案二：自增 ID + Base62\n```python\nimport string\n\nCHARS = string.ascii_letters + string.digits\n\ndef id_to_short_url(id):\n    result = []\n    while id:\n        result.append(CHARS[id % 62])\n        id //= 62\n    return ''.join(reversed(result))\n```\n\n## 数据库设计\n\n```sql\nCREATE TABLE url_mapping (\n  id BIGINT PRIMARY KEY AUTO_INCREMENT,\n  short_code VARCHAR(10) UNIQUE,\n  long_url TEXT,\n  created_at TIMESTAMP,\n  expires_at TIMESTAMP,\n  click_count INT DEFAULT 0\n);\n```\n\n## 性能优化\n\n1. Redis 缓存热点链接\n2. 布隆过滤器防止缓存穿透\n3. 分库分表应对海量数据",
        "type": "system_design",
        "difficulty": 3,
        "company": "字节跳动",
        "role": "后端开发",
        "tags": ["系统设计", "短链接"],
    },
    {
        "question": "React 中 key 的作用是什么？为什么列表渲染必须加 key？",
        "answer": "## key 的作用\n\nkey 是 React 用于追踪哪些元素被修改、添加或删除的标识符。\n\n## 为什么需要 key\n\n### 没有 key 的问题\n\n```jsx\n// React 会按索引比较，导致不必要的更新\n<ul>\n  {items.map((item, index) => (\n    <li key={index}>{item.text}</li>  // 不推荐\n  ))}\n</ul>\n```\n\n### 使用唯一 id\n\n```jsx\n<ul>\n  {items.map(item => (\n    <li key={item.id}>{item.text}</li>\n  ))}\n</ul>\n```\n\n## diff 算法流程\n\n1. 遍历新列表，对每个元素：\n   - 有相同 key → 复用节点，更新属性\n   - 无相同 key → 创建新节点\n2. 检查旧列表中是否有被删除的节点\n\n## 使用 index 作为 key 的问题\n\n1. 列表排序时，所有组件都会重新渲染\n2. 列表项有状态时，状态会错乱\n3. 性能下降\n\n## 最佳实践\n\n- 使用稳定的唯一标识（如数据库 id）\n- 避免使用 index（除非列表是静态的）\n- key 只需要在兄弟节点中唯一",
        "type": "theory",
        "difficulty": 1,
        "company": "阿里巴巴",
        "role": "前端开发",
        "tags": ["React", "Virtual DOM"],
    },
    {
        "question": "实现 Promise.all 方法",
        "answer": "## 实现\n\n```javascript\nfunction promiseAll(promises) {\n  return new Promise((resolve, reject) => {\n    const results = [];\n    let completed = 0;\n    const total = promises.length;\n\n    if (total === 0) {\n      resolve(results);\n      return;\n    }\n\n    promises.forEach((promise, index) => {\n      Promise.resolve(promise)\n        .then(value => {\n          results[index] = value;\n          completed++;\n          if (completed === total) {\n            resolve(results);\n          }\n        })\n        .catch(reject);\n    });\n  });\n}\n```\n\n## 关键点\n\n1. 用 `Promise.resolve()` 处理非 Promise 值\n2. 用 `index` 保证结果顺序\n3. 用计数器判断是否全部完成\n4. 任何一个 reject 就立即 reject\n\n## 测试\n\n```javascript\nconst p1 = Promise.resolve(1);\nconst p2 = new Promise(r => setTimeout(() => r(2), 100));\nconst p3 = 3;\n\npromiseAll([p1, p2, p3]).then(console.log); // [1, 2, 3]\n```",
        "type": "coding",
        "difficulty": 2,
        "company": "美团",
        "role": "前端开发",
        "tags": ["JavaScript", "Promise", "手写题"],
    },
    {
        "question": "什么是虚拟滚动？如何实现？",
        "answer": "## 概念\n\n虚拟滚动（Virtual Scrolling）是一种优化长列表渲染的技术，只渲染可视区域内的元素，大幅减少 DOM 节点数量。\n\n## 核心原理\n\n```\n可视区域高度: 400px\n每项高度: 40px\n可见项数: 10\n\n总数据: 10000 条\n实际渲染: ~12 条（多渲染 2 条作为缓冲）\n```\n\n## 实现\n\n```jsx\nfunction VirtualList({ items, itemHeight, containerHeight }) {\n  const [scrollTop, setScrollTop] = useState(0);\n\n  const startIndex = Math.floor(scrollTop / itemHeight);\n  const endIndex = Math.min(\n    startIndex + Math.ceil(containerHeight / itemHeight) + 1,\n    items.length\n  );\n\n  const visibleItems = items.slice(startIndex, endIndex);\n  const totalHeight = items.length * itemHeight;\n  const offsetY = startIndex * itemHeight;\n\n  return (\n    <div\n      style={{ height: containerHeight, overflow: 'auto' }}\n      onScroll={e => setScrollTop(e.target.scrollTop)}\n    >\n      <div style={{ height: totalHeight }}>\n        <div style={{ transform: `translateY(${offsetY}px)` }}>\n          {visibleItems.map((item, i) => (\n            <div key={startIndex + i} style={{ height: itemHeight }}>\n              {item.name}\n            </div>\n          ))}\n        </div>\n      </div>\n    </div>\n  );\n}\n```\n\n## 优化\n\n1. 使用 `requestAnimationFrame` 优化滚动事件\n2. 复用 DOM 节点（对象池）\n3. 支持动态高度\n4. 使用 `IntersectionObserver` 替代滚动监听",
        "type": "theory",
        "difficulty": 2,
        "company": "腾讯",
        "role": "前端开发",
        "tags": ["性能优化", "React"],
    },
]

print("正在添加测试题目...")

for q in questions:
    data = QuestionCreate(**q)
    result, is_new = db.upsert_question(data, dedup_threshold=0.3)
    status = "新增" if is_new else "更新频率"
    print(f"  [{status}] {result.question[:30]}... (id={result.id})")

print(f"\n完成！共 {len(questions)} 道题目")
