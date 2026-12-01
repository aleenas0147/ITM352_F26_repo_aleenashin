// Runs the quiz in the browser: gets questions from the API, shows one at a
// time, sends each answer to the server for instant feedback, then saves the score.
// AI use: Wrote an outline and filled in by Claude; I simplified it and added comments.

const difficulty = document.getElementById("quiz").dataset.difficulty;
let questions = [];
let current = 0;

// Show an error message on the page instead of crashing
function showError(message) {
  document.getElementById("error").textContent = message;
}

// Send JSON to the server and return the JSON reply (throws on error)
async function api(url, body) {
  const options = body ? { method: "POST", headers: { "Content-Type": "application/json" },
                           body: JSON.stringify(body) } : {};
  const response = await fetch(url, options);
  const data = await response.json();
  if (!response.ok) throw new Error(data.error || "Something went wrong.");
  return data;
}

function showQuestion() {
  const q = questions[current];
  document.getElementById("status").textContent = `Question ${current + 1} of ${questions.length}`;
  document.getElementById("question").textContent = q.text;
  document.getElementById("feedback").textContent = "";
  document.getElementById("next").hidden = true;

  const box = document.getElementById("options");
  box.innerHTML = "";
  q.options.forEach(option => {
    const button = document.createElement("button");
    button.className = "option";
    button.textContent = option;
    button.onclick = () => checkAnswer(q.id, option, button);
    box.appendChild(button);
  });
}

async function checkAnswer(id, choice, clicked) {
  // Lock the options so the question can only be answered once
  document.querySelectorAll(".option").forEach(b => b.disabled = true);
  try {
    const result = await api("/api/answer", { id, choice });
    clicked.classList.add(result.correct ? "right" : "wrong");
    document.getElementById("feedback").textContent = result.correct
      ? `Correct! Score: ${result.correct_count}`
      : `Wrong. The answer was ${result.answer}. Score: ${result.correct_count}`;
    document.getElementById("next").hidden = false;
  } catch (err) {
    showError(err.message);
  }
}

async function finishQuiz() {
  document.getElementById("question-box").hidden = true;
  document.getElementById("status").textContent = "Quiz complete!";
  try {
    const r = await api("/api/scores", {});
    let html = `<p>Correct: ${r.correct} &nbsp; Incorrect: ${r.incorrect}</p>
                <p>Points: ${r.points}/${r.max_points} &nbsp; Time: ${r.seconds} seconds</p>`;
    if (r.missed.length) {
      html += "<h2>Areas for improvement</h2><ul>" +
        r.missed.map(m => `<li>${m.text} <em>Answer: ${m.answer}</em></li>`).join("") + "</ul>";
    } else {
      html += "<p>Perfect score! Try a harder level next.</p>";
    }
    const results = document.getElementById("results");
    results.innerHTML = html;
    results.hidden = false;
  } catch (err) {
    showError(err.message);
  }
}

document.getElementById("next").onclick = () => {
  current++;
  current < questions.length ? showQuestion() : finishQuiz();
};

// Start: load the questions for the chosen difficulty
api(`/api/questions?difficulty=${difficulty}`)
  .then(data => {
    questions = data;
    document.getElementById("question-box").hidden = false;
    showQuestion();
  })
  .catch(err => {
    document.getElementById("status").textContent = "";
    showError(err.message);
  });
