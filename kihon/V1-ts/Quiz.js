const { useState, useEffect } = React;

const categoryColors = {
  "コンピュータ構成": "#00d4ff",
  "データ構造": "#ff6b35",
  "ネットワーク": "#7ee8a2",
  "アルゴリズム": "#f7971e",
  "データベース": "#c471ed",
  "セキュリティ": "#ff416c",
  "OS": "#4facfe",
  "ソフトウェア開発": "#43e97b",
};

function Quiz() {
  const [questions, setQuestions] = useState([]);
  const [current, setCurrent] = useState(0);
  const [selected, setSelected] = useState(null);
  const [showResult, setShowResult] = useState(false);
  const [score, setScore] = useState(0);
  const [answers, setAnswers] = useState([]);
  const [confirmed, setConfirmed] = useState(false);
  const [started, setStarted] = useState(false);
  const [showExplanation, setShowExplanation] = useState(false);
  const [reviewMode, setReviewMode] = useState(false);
  const [reviewIndex, setReviewIndex] = useState(0);

  useEffect(() => {
    fetch("./questions.json")
      .then(res => res.json())
      .then(data => setQuestions(data))
      .catch(err => console.error("failed to load questions", err));
  }, []);

  const q = questions[current];
  const catColor = categoryColors[q?.category] || "#fff";

  const handleSelect = (i) => {
    if (confirmed) return;
    setSelected(i);
  };

  const handleConfirm = () => {
    if (selected === null) return;
    const correct = selected === q.answer;
    setAnswers([...answers, { question: q, selected, correct }]);
    if (correct) setScore(s => s + 1);
    setConfirmed(true);
  };

  const handleNext = () => {
    if (current + 1 >= questions.length) {
      setShowResult(true);
    } else {
      setCurrent(c => c + 1);
      setSelected(null);
      setConfirmed(false);
      setShowExplanation(false);
    }
  };

  const restart = () => {
    setCurrent(0); setSelected(null); setShowResult(false);
    setScore(0); setAnswers([]); setConfirmed(false);
    setStarted(false); setShowExplanation(false);
    setReviewMode(false); setReviewIndex(0);
  };

  const percent = questions.length === 0 ? 0 : Math.round((score / questions.length) * 100);

  const grade = percent >= 80 ? { label: "合格圏内！", color: "#43e97b", icon: "🏆" }
    : percent >= 60 ? { label: "もう少し！", color: "#f7971e", icon: "📚" }
    : { label: "要復習", color: "#ff416c", icon: "💪" };

  if (!started) return (
    <div style={{
      minHeight: "100vh", background: "#0a0e1a",
      display: "flex", alignItems: "center", justifyContent: "center",
      fontFamily: "'Courier New', monospace", color: "#e0e6ff",
      padding: "20px"
    }}>
      <div style={{ textAlign: "center", maxWidth: 600 }}>
        <div style={{ fontSize: 64, marginBottom: 8 }}>💻</div>
        <h1 style={{
          fontSize: "clamp(28px, 5vw, 48px)", fontWeight: 900,
          background: "linear-gradient(90deg, #00d4ff, #7ee8a2, #c471ed)",
          WebkitBackgroundClip: "text", WebkitTextFillColor: "transparent",
          margin: "0 0 12px 0", letterSpacing: "-1px"
        }}>基本情報技術者試験</h1>
        <p style={{ fontSize: 20, color: "#8892b0", margin: "0 0 8px 0" }}>模擬クイズ</p>
        <div style={{
          background: "rgba(255,255,255,0.04)", border: "1px solid rgba(255,255,255,0.1)",
          borderRadius: 16, padding: "24px", margin: "32px 0",
          display: "grid", gridTemplateColumns: "1fr 1fr 1fr", gap: 16
        }}>
          {[["📝", "10問", "全問題数"], ["⏱", "無制限", "解答時間"], ["📊", "80%", "合格ライン"]].map(([icon, val, label]) => (
            <div key={label}>
              <div style={{ fontSize: 28 }}>{icon}</div>
              <div style={{ fontSize: 22, fontWeight: 700, color: "#00d4ff" }}>{val}</div>
              <div style={{ fontSize: 12, color: "#8892b0" }}>{label}</div>
            </div>
          ))}
        </div>
        <p style={{ color: "#8892b0", fontSize: 14, margin: "0 0 32px 0" }}>
          カバー範囲：コンピュータ構成 / アルゴリズム / データベース / ネットワーク / セキュリティ / OS / 開発手法
        </p>
        <button onClick={() => setStarted(true)} style={{
          background: "linear-gradient(135deg, #00d4ff, #0099cc)",
          border: "none", borderRadius: 12, padding: "16px 48px",
          color: "#fff", fontSize: 18, fontWeight: 700, cursor: "pointer",
          letterSpacing: "2px", transition: "transform 0.2s, box-shadow 0.2s",
          boxShadow: "0 4px 20px rgba(0,212,255,0.4)"
        }}
          onMouseEnter={e => { e.target.style.transform = "translateY(-2px)"; e.target.style.boxShadow = "0 8px 30px rgba(0,212,255,0.6)"; }}
          onMouseLeave={e => { e.target.style.transform = "none"; e.target.style.boxShadow = "0 4px 20px rgba(0,212,255,0.4)"; }}
        >
          START
        </button>
      </div>
    </div>
  );

  if (questions.length === 0) {
    return (
      <div style={{ minHeight: "100vh", background: "#0a0e1a", display: "flex", alignItems: "center", justifyContent: "center", color: "#e0e6ff", fontFamily: "'Courier New', monospace" }}>
        <div>問題を読み込み中です...</div>
      </div>
    );
  }

  if (showResult && reviewMode) {
    const ra = answers[reviewIndex];
    return (
      <div style={{ minHeight: "100vh", background: "#0a0e1a", fontFamily: "'Courier New', monospace", color: "#e0e6ff", padding: "20px" }}>
        <div style={{ maxWidth: 680, margin: "0 auto", paddingTop: 40 }}>
          <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 24 }}>
            <button onClick={() => setReviewMode(false)} style={{ background: "none", border: "1px solid #8892b0", color: "#8892b0", borderRadius: 8, padding: "8px 16px", cursor: "pointer", fontFamily: "inherit" }}>← 結果に戻る</button>
            <span style={{ color: "#8892b0", fontSize: 14 }}>{reviewIndex + 1} / {answers.length}</span>
          </div>
          <div style={{ background: "rgba(255,255,255,0.04)", border: `1px solid ${ra.correct ? "#43e97b" : "#ff416c"}`, borderRadius: 16, padding: 28 }}>
            <div style={{ display: "flex", gap: 8, marginBottom: 16 }}>
              <span style={{ background: categoryColors[ra.question.category] + "22", color: categoryColors[ra.question.category], borderRadius: 6, padding: "4px 10px", fontSize: 12, fontWeight: 700 }}>{ra.question.category}</span>
              <span style={{ background: ra.correct ? "#43e97b22" : "#ff416c22", color: ra.correct ? "#43e97b" : "#ff416c", borderRadius: 6, padding: "4px 10px", fontSize: 12, fontWeight: 700 }}>{ra.correct ? "✓ 正解" : "✗ 不正解"}</span>
            </div>
            <p style={{ fontSize: 18, lineHeight: 1.7, marginBottom: 20 }}>{ra.question.question}</p>
            {ra.question.options.map((opt, i) => (
              <div key={i} style={{
                padding: "12px 16px", borderRadius: 10, marginBottom: 8,
                background: i === ra.question.answer ? "rgba(67,233,122,0.15)" : i === ra.selected && !ra.correct ? "rgba(255,65,108,0.15)" : "rgba(255,255,255,0.04)",
                border: `1px solid ${i === ra.question.answer ? "#43e97b" : i === ra.selected && !ra.correct ? "#ff416c" : "rgba(255,255,255,0.1)"}`,
                fontSize: 15, color: i === ra.question.answer ? "#43e97b" : i === ra.selected && !ra.correct ? "#ff416c" : "#e0e6ff"
              }}>
                {i === ra.question.answer ? "✓ " : i === ra.selected && !ra.correct ? "✗ " : ""}{opt}
              </div>
            ))}
            <div style={{ background: "rgba(0,212,255,0.08)", border: "1px solid rgba(0,212,255,0.2)", borderRadius: 10, padding: 16, marginTop: 16 }}>
              <p style={{ color: "#00d4ff", fontSize: 13, margin: 0, fontWeight: 700, marginBottom: 6 }}>💡 解説</p>
              <p style={{ color: "#ccd6f6", fontSize: 14, margin: 0, lineHeight: 1.7 }}>{ra.question.explanation}</p>
            </div>
          </div>
          <div style={{ display: "flex", gap: 12, marginTop: 20, justifyContent: "center" }}>
            <button onClick={() => setReviewIndex(Math.max(0, reviewIndex - 1))} disabled={reviewIndex === 0}
              style={{ background: "rgba(255,255,255,0.08)", border: "1px solid rgba(255,255,255,0.15)", color: reviewIndex === 0 ? "#4a5568" : "#e0e6ff", borderRadius: 10, padding: "10px 24px", cursor: reviewIndex === 0 ? "not-allowed" : "pointer", fontFamily: "inherit" }}>← 前へ</button>
            <button onClick={() => setReviewIndex(Math.min(answers.length - 1, reviewIndex + 1))} disabled={reviewIndex === answers.length - 1}
              style={{ background: "rgba(255,255,255,0.08)", border: "1px solid rgba(255,255,255,0.15)", color: reviewIndex === answers.length - 1 ? "#4a5568" : "#e0e6ff", borderRadius: 10, padding: "10px 24px", cursor: reviewIndex === answers.length - 1 ? "not-allowed" : "pointer", fontFamily: "inherit" }}>次へ →</button>
          </div>
        </div>
      </div>
    );
  }

  if (showResult) return (
    <div style={{ minHeight: "100vh", background: "#0a0e1a", fontFamily: "'Courier New', monospace", color: "#e0e6ff", padding: "20px", display: "flex", alignItems: "center", justifyContent: "center" }}>
      <div style={{ maxWidth: 600, width: "100%", textAlign: "center" }}>
        <div style={{ fontSize: 72, marginBottom: 16 }}>{grade.icon}</div>
        <h2 style={{ fontSize: 36, fontWeight: 900, margin: "0 0 8px 0", color: grade.color }}>{grade.label}</h2>
        <div style={{ fontSize: 80, fontWeight: 900, background: `linear-gradient(135deg, ${grade.color}, #fff)`, WebkitBackgroundClip: "text", WebkitTextFillColor: "transparent", lineHeight: 1 }}>{percent}%</div>
        <p style={{ color: "#8892b0", fontSize: 18, margin: "8px 0 32px 0" }}>{score} / {questions.length} 問正解</p>
        
        <div style={{ background: "rgba(255,255,255,0.04)", borderRadius: 16, padding: 24, marginBottom: 24, textAlign: "left" }}>
          <h3 style={{ fontSize: 14, color: "#8892b0", margin: "0 0 16px 0", letterSpacing: "2px" }}>RESULT BREAKDOWN</h3>
          {answers.map((a, i) => (
            <div key={i} style={{ display: "flex", alignItems: "center", gap: 12, padding: "8px 0", borderBottom: "1px solid rgba(255,255,255,0.05)" }}>
              <span style={{ color: a.correct ? "#43e97b" : "#ff416c", fontSize: 18, width: 24 }}>{a.correct ? "✓" : "✗"}</span>
              <span style={{ fontSize: 11, background: categoryColors[a.question.category] + "22", color: categoryColors[a.question.category], borderRadius: 4, padding: "2px 8px", whiteSpace: "nowrap" }}>{a.question.category}</span>
              <span style={{ fontSize: 13, color: "#ccd6f6", flex: 1 }}>Q{i + 1}: {a.question.question.slice(0, 30)}...</span>
            </div>
          ))}
        </div>

        <div style={{ display: "flex", gap: 12, justifyContent: "center" }}>
          <button onClick={() => { setReviewMode(true); setReviewIndex(0); }} style={{
            background: "rgba(255,255,255,0.08)", border: "1px solid rgba(255,255,255,0.2)",
            color: "#e0e6ff", borderRadius: 12, padding: "14px 28px", cursor: "pointer",
            fontSize: 15, fontFamily: "inherit", fontWeight: 700
          }}>復習モード</button>
          <button onClick={restart} style={{
            background: "linear-gradient(135deg, #00d4ff, #0099cc)", border: "none",
            color: "#fff", borderRadius: 12, padding: "14px 28px", cursor: "pointer",
            fontSize: 15, fontFamily: "inherit", fontWeight: 700, boxShadow: "0 4px 20px rgba(0,212,255,0.4)"
          }}>もう一度挑戦</button>
        </div>
      </div>
    </div>
  );

  const progress = questions.length === 0 ? 0 : (current / questions.length) * 100;

  return (
    <div style={{ minHeight: "100vh", background: "#0a0e1a", fontFamily: "'Courier New', monospace", color: "#e0e6ff", padding: "20px" }}>
      <div style={{ maxWidth: 680, margin: "0 auto", paddingTop: 40 }}>
        {/* Header */}
        <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 24 }}>
          <span style={{ fontSize: 13, color: "#8892b0", letterSpacing: "2px" }}>基本情報クイズ</span>
          <span style={{ fontSize: 15, fontWeight: 700, color: "#00d4ff" }}>{current + 1} / {questions.length}</span>
        </div>
        
        {/* Progress bar */}
        <div style={{ height: 4, background: "rgba(255,255,255,0.08)", borderRadius: 4, marginBottom: 32, overflow: "hidden" }}>
          <div style={{ height: "100%", width: `${progress}%`, background: "linear-gradient(90deg, #00d4ff, #7ee8a2)", borderRadius: 4, transition: "width 0.5s ease" }} />
        </div>

        {/* Question card */}
        <div style={{ background: "rgba(255,255,255,0.04)", border: "1px solid rgba(255,255,255,0.1)", borderRadius: 20, padding: "32px", marginBottom: 20 }}>
          <div style={{ display: "flex", gap: 8, marginBottom: 20 }}>
            <span style={{ background: catColor + "22", color: catColor, borderRadius: 6, padding: "4px 12px", fontSize: 12, fontWeight: 700, letterSpacing: "1px" }}>
              {q.category}
            </span>
          </div>
          <p style={{ fontSize: "clamp(16px, 3vw, 20px)", lineHeight: 1.8, margin: 0, fontWeight: 500 }}>{q.question}</p>
        </div>

        {/* Options */}
        <div style={{ display: "flex", flexDirection: "column", gap: 10, marginBottom: 24 }}>
          {q.options.map((opt, i) => {
            let bg = "rgba(255,255,255,0.04)";
            let border = "rgba(255,255,255,0.1)";
            let color = "#e0e6ff";
            if (confirmed) {
              if (i === q.answer) { bg = "rgba(67,233,122,0.12)"; border = "#43e97b"; color = "#43e97b"; }
              else if (i === selected) { bg = "rgba(255,65,108,0.12)"; border = "#ff416c"; color = "#ff416c"; }
            }
             else if (i === selected) {
              bg = "rgba(0,212,255,0.12)"; border = "#00d4ff"; color = "#00d4ff";
            }
            return (
              <button key={i} onClick={() => handleSelect(i)} style={{
                background: bg, border: `1px solid ${border}`, borderRadius: 12,
                padding: "16px 20px", textAlign: "left", color, fontSize: 15,
                cursor: confirmed ? "default" : "pointer", fontFamily: "inherit",
                transition: "all 0.2s", lineHeight: 1.5
              }}
                onMouseEnter={e => { if (!confirmed && i !== selected) e.currentTarget.style.background = "rgba(255,255,255,0.08)"; }}
                onMouseLeave={e => { if (!confirmed && i !== selected) e.currentTarget.style.background = "rgba(255,255,255,0.04)"; }}
              >
                <span style={{ opacity: 0.5, marginRight: 12 }}>{"ABCD"[i]}.</span>{opt}
              </button>
            );
          })}
        </div>

        {/* Explanation */}
        {confirmed && showExplanation && (
          <div style={{ background: "rgba(0,212,255,0.08)", border: "1px solid rgba(0,212,255,0.25)", borderRadius: 14, padding: 20, marginBottom: 20 }}>
            <p style={{ color: "#00d4ff", margin: "0 0 8px 0", fontWeight: 700, fontSize: 13 }}>💡 解説</p>
            <p style={{ color: "#ccd6f6", margin: 0, lineHeight: 1.8, fontSize: 14 }}>{q.explanation}</p>
          </div>
        )}

        {/* Actions */}
        <div style={{ display: "flex", gap: 12, justifyContent: "flex-end" }}>
          {confirmed && !showExplanation && (
            <button onClick={() => setShowExplanation(true)} style={{
              background: "rgba(0,212,255,0.1)", border: "1px solid rgba(0,212,255,0.3)",
              color: "#00d4ff", borderRadius: 12, padding: "14px 24px",
              cursor: "pointer", fontSize: 14, fontFamily: "inherit", fontWeight: 700
            }}>解説を見る</button>
          )}
          {!confirmed ? (
            <button onClick={handleConfirm} disabled={selected === null} style={{
              background: selected === null ? "rgba(255,255,255,0.05)" : "linear-gradient(135deg, #00d4ff, #0099cc)",
              border: "none", color: selected === null ? "#4a5568" : "#fff",
              borderRadius: 12, padding: "14px 32px", cursor: selected === null ? "not-allowed" : "pointer",
              fontSize: 15, fontFamily: "inherit", fontWeight: 700,
              boxShadow: selected !== null ? "0 4px 20px rgba(0,212,255,0.4)" : "none",
              transition: "all 0.2s"
            }}>回答する</button>
          ) : (
            <button onClick={handleNext} style={{
              background: "linear-gradient(135deg, #43e97b, #38d974)",
              border: "none", color: "#0a0e1a", borderRadius: 12, padding: "14px 32px",
              cursor: "pointer", fontSize: 15, fontFamily: "inherit", fontWeight: 900,
              boxShadow: "0 4px 20px rgba(67,233,122,0.4)"
            }}>{current + 1 >= questions.length ? "結果を見る" : "次の問題 →"}</button>
          )}
        </div>
      </div>
    </div>
  );
}

window.Quiz = Quiz;
