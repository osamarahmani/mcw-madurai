const welcome = document.querySelector("#welcome");
const transcript = document.querySelector("#transcript");
const stage = document.querySelector("#stage");
const form = document.querySelector("#composer");
const questionField = document.querySelector("#question");
const sendButton = document.querySelector("#send");
const mobileReset = document.querySelector(".mobile-reset");

let request = null;
let previous = "";

function element(tag, className, text) {
  const node = document.createElement(tag);
  if (className) node.className = className;
  if (text) node.textContent = text;
  return node;
}

function icon(name) {
  const svg = document.createElementNS("http://www.w3.org/2000/svg", "svg");
  const use = document.createElementNS("http://www.w3.org/2000/svg", "use");
  svg.setAttribute("class", "icon");
  svg.setAttribute("aria-hidden", "true");
  use.setAttribute("href", `#i-${name}`);
  svg.append(use);
  return svg;
}

function updateComposer() {
  questionField.style.height = "40px";
  questionField.style.height = `${Math.min(questionField.scrollHeight, 128)}px`;
  sendButton.disabled = !!request || !questionField.value.trim();
}

function addUserQuestion(question) {
  const turn = element("article", "turn user-turn");
  turn.setAttribute("aria-label", "Your question");
  turn.append(element("p", "", question));
  transcript.append(turn);
}

function addAssistantMessage() {
  const turn = element("article", "turn assistant-turn");
  const avatar = element("span", "avatar");
  avatar.append(icon("mark"));
  const card = element("div", "response-card");
  card.append(element("h2", "", "MCW Assistant"), element("p", "", "Checking the college sources…"));
  turn.append(avatar, card);
  transcript.append(turn);
  turn.scrollIntoView({ block: "nearest" });
  return card;
}

function showAnswer(card, answer, sources) {
  card.lastElementChild.remove();
  for (const block of answer.split("\n\n")) {
    if (block.startsWith("- ")) {
      const list = element("ul");
      for (const line of block.split("\n")) list.append(element("li", "", line.slice(2)));
      card.append(list);
    } else {
      card.append(element("p", "", block));
    }
  }
  if (sources.length) {
    const links = element("div", "sources");
    for (const source of sources) {
      const link = element("a", "", source.title);
      link.href = source.url;
      link.target = "_blank";
      link.rel = "noopener";
      link.append(icon("external"));
      links.append(link);
    }
    card.append(links);
  }
  card.scrollIntoView({ block: card.offsetHeight > stage.clientHeight ? "start" : "nearest" });
}

async function ask(question) {
  if (request || !question) return;

  const current = new AbortController();
  request = current;
  questionField.value = "";
  updateComposer();
  welcome.hidden = true;
  transcript.hidden = false;
  mobileReset.hidden = false;
  addUserQuestion(question);
  const card = addAssistantMessage();

  try {
    const response = await fetch("/api/ask", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ question, previous }),
      signal: current.signal,
    });
    const data = await response.json();
    if (!response.ok) throw new Error(data.error);
    if (request !== current) return;
    showAnswer(card, data.answer, data.sources);
    previous = question;
  } catch {
    if (request !== current) return;
    showAnswer(card, "The assistant couldn’t load an answer. Try sending your question again.", []);
    if (!questionField.value) questionField.value = question;
  } finally {
    if (request === current) {
      request = null;
      updateComposer();
    }
  }
}

questionField.addEventListener("input", updateComposer);
questionField.addEventListener("keydown", (event) => {
  if (event.key === "Enter" && !event.shiftKey && !event.isComposing) {
    event.preventDefault();
    if (!sendButton.disabled) form.requestSubmit();
  }
});

form.addEventListener("submit", (event) => {
  event.preventDefault();
  ask(questionField.value.trim());
});

document.querySelectorAll("[data-question]").forEach((button) => {
  button.addEventListener("click", () => ask(button.dataset.question));
});

document.querySelectorAll("[data-reset]").forEach((button) => {
  button.addEventListener("click", () => {
    request?.abort();
    request = null;
    previous = "";
    transcript.replaceChildren();
    transcript.hidden = true;
    mobileReset.hidden = true;
    welcome.hidden = false;
    stage.scrollTop = 0;
    questionField.value = "";
    updateComposer();
    questionField.focus();
  });
});
