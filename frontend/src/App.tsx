import { BrowserRouter, Routes, Route } from "react-router-dom"
import Layout from "./components/Layout"
import HomePage from "./pages/HomePage"
import QuestionsPage from "./pages/QuestionsPage"
import QuestionDetailPage from "./pages/QuestionDetailPage"
import ExtractPage from "./pages/ExtractPage"
import TagsPage from "./pages/TagsPage"

export default function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route element={<Layout />}>
          <Route path="/" element={<HomePage />} />
          <Route path="/questions" element={<QuestionsPage />} />
          <Route path="/questions/:id" element={<QuestionDetailPage />} />
          <Route path="/extract" element={<ExtractPage />} />
          <Route path="/tags" element={<TagsPage />} />
        </Route>
      </Routes>
    </BrowserRouter>
  )
}
