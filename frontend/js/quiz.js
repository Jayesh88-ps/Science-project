async function generateQuiz() {
  try {
    const topic = document.getElementById("topic").value;
    if (!topic) {
      alert('Please enter a topic');
      return;
    }

    const res = await fetch("http://localhost:8000/quiz", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ topic })
    });

    if (!res.ok) {
      throw new Error(`HTTP error! status: ${res.status}`);
    }

    const data = await res.json();
    const quizDiv = document.getElementById("quiz");
    quizDiv.innerHTML = "";

    data.questions.forEach((q, i) => {
      const card = document.createElement('div');
      card.className = 'quiz-card card show';
      card.innerHTML = `
        <h3>Q${i + 1}. ${q.question}</h3>
        <div class="options">
          ${q.options.map((o, j) => `<div class="option-pill">${o}</div>`).join("")}
        </div>
        <p class="answer"><strong>Answer: ${q.answer}</strong></p>
      `;
      quizDiv.appendChild(card);
    });
  } catch (error) {
    console.error('Error generating quiz:', error);
    alert('Error: ' + error.message);
  }
}
