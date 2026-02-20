const mockQuestions = [
  {
    questionId: "q_0001",
    questionText: "宅地建物取引業法で定義する「宅地」に含まれるものはどれか。",
    options: [
      { key: "1", text: "農地" },
      { key: "2", text: "採草放牧地" },
      { key: "3", text: "森林" },
      { key: "4", text: "道路" }
    ],
    correctAnswer: "4",
    explanation: "宅地には、現に建物が建っている土地や建築予定の土地などが含まれる。"
  },
  {
    questionId: "q_0002",
    questionText: "民法上の意思表示に関する次の記述のうち、正しいものはどれか。",
    options: [
      { key: "1", text: "虚偽表示は常に無効であり、取消しはできない。" },
      { key: "2", text: "詐欺による意思表示は取り消すことができる。" },
      { key: "3", text: "錯誤による意思表示は常に無効となる。" },
      { key: "4", text: "暴力による意思表示は有効である。" }
    ],
    correctAnswer: "2",
    explanation: "詐欺による意思表示は取り消すことができる。錯誤は要件次第で無効となる。"
  },
  {
    questionId: "q_0003",
    questionText: "宅地建物取引士の重要事項説明について正しいものはどれか。",
    options: [
      { key: "1", text: "宅建業者の従業員であれば誰でも説明できる。" },
      { key: "2", text: "書面を交付しなくても口頭説明のみでよい。" },
      { key: "3", text: "取引主任者証の提示は不要である。" },
      { key: "4", text: "宅地建物取引士が書面を交付して説明しなければならない。" }
    ],
    correctAnswer: "4",
    explanation: "重要事項説明は宅地建物取引士が行い、書面を交付して説明する義務がある。"
  },
  {
    questionId: "q_0004",
    questionText: "所有権移転登記について正しいものはどれか。",
    options: [
      { key: "1", text: "登記をしなければ所有権は発生しない。" },
      { key: "2", text: "登記は対抗要件であり、第三者に主張するために必要である。" },
      { key: "3", text: "登記は任意であり、誰にも効力を持たない。" },
      { key: "4", text: "登記は借主が行う義務がある。" }
    ],
    correctAnswer: "2",
    explanation: "所有権移転の登記は対抗要件であり、第三者に対して権利を主張するために必要。"
  },
  {
    questionId: "q_0005",
    questionText: "建物賃貸借契約に関する説明として正しいものはどれか。",
    options: [
      { key: "1", text: "賃貸借契約は必ず書面でなければならない。" },
      { key: "2", text: "賃料の支払時期は法律で一律に決められている。" },
      { key: "3", text: "定期借家契約では、あらかじめ更新しない旨を定めることができる。" },
      { key: "4", text: "賃借人は途中解約を全くできない。" }
    ],
    correctAnswer: "3",
    explanation: "定期借家契約では、期間満了で終了することをあらかじめ合意できる。"
  }
];

let currentIndex = 0;
let correctCount = 0;
let answeredCount = 0;
let currentSelected = null;

const questionCounterEl = document.getElementById("question-counter");
const scoreEl = document.getElementById("score");
const questionTextEl = document.getElementById("question-text");
const optionsEl = document.getElementById("options");
const feedbackEl = document.getElementById("feedback");
const nextBtn = document.getElementById("next-btn");
const resultEl = document.getElementById("result");

function renderQuestion() {
  const q = mockQuestions[currentIndex];
  currentSelected = null;

  questionCounterEl.textContent = `Q ${currentIndex + 1} / ${mockQuestions.length}`;
  questionTextEl.textContent = q.questionText;
  optionsEl.innerHTML = "";
  feedbackEl.className = "feedback hidden";
  feedbackEl.textContent = "";
  nextBtn.disabled = true;

  q.options.forEach(opt => {
    const btn = document.createElement("button");
    btn.textContent = `${opt.key}. ${opt.text}`;
    btn.dataset.key = opt.key;
    btn.addEventListener("click", () => onSelectOption(opt.key));
    optionsEl.appendChild(btn);
  });
}

function onSelectOption(key) {
  currentSelected = key;

  Array.from(optionsEl.children).forEach(btn => {
    btn.classList.toggle("selected", btn.dataset.key === key);
  });

  checkAnswer();
}

function checkAnswer() {
  if (!currentSelected) return;

  const q = mockQuestions[currentIndex];
  const isCorrect = currentSelected === q.correctAnswer;

  answeredCount += 1;
  if (isCorrect) correctCount += 1;

  scoreEl.textContent = `正答 ${correctCount} / ${answeredCount}`;

  feedbackEl.classList.remove("hidden", "correct", "wrong");
  feedbackEl.classList.add(isCorrect ? "correct" : "wrong");
  feedbackEl.textContent =
    (isCorrect ? "正解です。" : "不正解です。") +
    (q.explanation ? " " + q.explanation : "");

  nextBtn.disabled = false;

  Array.from(optionsEl.children).forEach(btn => {
    btn.disabled = true;
  });
}

function goNext() {
  currentIndex += 1;

  if (currentIndex >= mockQuestions.length) {
    showResult();
    return;
  }

  renderQuestion();
}

function showResult() {
  questionTextEl.textContent = "";
  optionsEl.innerHTML = "";
  feedbackEl.className = "feedback hidden";
  nextBtn.disabled = true;

  resultEl.classList.remove("hidden");
  resultEl.textContent = `セッション終了: 正答 ${correctCount} / ${mockQuestions.length}`;
}

nextBtn.addEventListener("click", goNext);

renderQuestion();

