"use client"
import { useState } from "react"

export default function Home() {
  const [idea, setIdea] = useState("")
  const [loading, setLoading] = useState(false)
  const [result, setResult] = useState<any>(null)
  const [stage, setStage] = useState("")

  const stages = [
    { key: "iris", label: "Iris — Analyzing idea" },
    { key: "archie", label: "Archie — Designing architecture" },
    { key: "cody", label: "Cody — Writing code" },
    { key: "bruno", label: "Bruno — Building plugin" },
    { key: "tessa", label: "Tessa — Testing UI" },
    { key: "reviewers", label: "Uma / Rex / Sage — Reviewing" },
    { key: "penny", label: "Penny — Market analysis" },
    { key: "parker", label: "Parker — Writing store listing" },
  ]

  async function handleBuild() {
    if (!idea.trim()) return
    setLoading(true)
    setResult(null)

    for (const s of stages) {
      setStage(s.label)
      await new Promise(r => setTimeout(r, 800))
    }

    const res = await fetch("http://localhost:8000/analyze", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ idea })
    })

    const data = await res.json()
    setResult(data)
    setLoading(false)
    setStage("")
  }

  return (
    <main className="min-h-screen bg-gray-950 text-white p-8">
      <div className="max-w-3xl mx-auto">

        <h1 className="text-4xl font-bold mb-2">Figma Plugin Builder</h1>
        <p className="text-gray-400 mb-8">Describe your idea. 8 AI agents build it for you.</p>

        <textarea
          className="w-full bg-gray-900 border border-gray-700 rounded-lg p-4 text-white placeholder-gray-500 resize-none focus:outline-none focus:border-purple-500 mb-4"
          rows={3}
          placeholder="e.g. A plugin that generates placeholder data for text layers..."
          value={idea}
          onChange={e => setIdea(e.target.value)}
          disabled={loading}
        />

        <button
          onClick={handleBuild}
          disabled={loading || !idea.trim()}
          className="w-full bg-purple-600 hover:bg-purple-700 disabled:bg-gray-700 disabled:cursor-not-allowed text-white font-medium py-3 rounded-lg transition-colors mb-8"
        >
          {loading ? "Building..." : "Build Plugin"}
        </button>

        {loading && (
          <div className="bg-gray-900 border border-gray-700 rounded-lg p-6 mb-8">
            <p className="text-purple-400 font-medium mb-4">Pipeline running...</p>
            {stages.map(s => (
              <div key={s.key} className="flex items-center gap-3 py-2">
                <div className={`w-2 h-2 rounded-full ${stage === s.label ? "bg-purple-400 animate-pulse" : "bg-gray-600"}`} />
                <span className={stage === s.label ? "text-white" : "text-gray-500"}>{s.label}</span>
              </div>
            ))}
          </div>
        )}

        {result && (
          <div className="space-y-4">

            <div className="bg-gray-900 border border-gray-700 rounded-lg p-6">
              <h2 className="text-lg font-semibold mb-3 text-purple-400">Plugin</h2>
              <p className="text-2xl font-bold">{result.prd?.pluginName}</p>
              <p className="text-gray-400 mt-1">{result.prd?.tagline}</p>
              <p className="text-gray-500 text-sm mt-3">{result.prd?.problemStatement}</p>
            </div>

            <div className="grid grid-cols-3 gap-4">
              <div className="bg-gray-900 border border-gray-700 rounded-lg p-4 text-center">
                <p className="text-2xl font-bold text-green-400">{result.ui_test?.score}%</p>
                <p className="text-gray-400 text-sm mt-1">UI Test</p>
              </div>
              <div className="bg-gray-900 border border-gray-700 rounded-lg p-4 text-center">
                <p className="text-2xl font-bold text-blue-400">{result.review?.combined_score}</p>
                <p className="text-gray-400 text-sm mt-1">Review Score</p>
              </div>
              <div className="bg-gray-900 border border-gray-700 rounded-lg p-4 text-center">
                <p className="text-2xl font-bold text-yellow-400">{result.pdr?.overallScore}/10</p>
                <p className="text-gray-400 text-sm mt-1">Market Score</p>
              </div>
            </div>

            <div className="bg-gray-900 border border-gray-700 rounded-lg p-6">
              <h2 className="text-lg font-semibold mb-3 text-purple-400">Store Listing</h2>
              <p className="font-medium">{result.listing?.shortDescription}</p>
              <p className="text-gray-400 text-sm mt-3">{result.listing?.fullDescription?.slice(0, 300)}...</p>
            </div>

            <a
              href={`http://localhost:8000/download/${result.job_id}`}
              className="block w-full bg-green-600 hover:bg-green-700 text-white font-medium py-3 rounded-lg transition-colors text-center"
            >
              Download Plugin ZIP
            </a>

          </div>
        )}
      </div>
    </main>
  )
}
