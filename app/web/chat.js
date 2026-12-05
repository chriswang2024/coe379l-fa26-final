const form = document.querySelector("#chat-form");
const questionField = document.querySelector("#question");
const sendButton = document.querySelector("#send");
const welcome = document.querySelector("#welcome");
const conversation = document.querySelector("#conversation");
const turnTemplate = document.querySelector("#turn-template");

let turnNumber = 0;

questionField.addEventListener("keydown", (event) => {
  if (event.key === "Enter" && !event.shiftKey && !event.isComposing) {
    event.preventDefault();
    form.requestSubmit();
  }
});

questionField.addEventListener("input", () => questionField.setCustomValidity(""));

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  if (sendButton.disabled) return;

  const question = questionField.value.trim();
  if (!question) {
    questionField.setCustomValidity("Please enter a question.");
    questionField.reportValidity();
    return;
  }

  turnNumber += 1;
  const turn = turnTemplate.content.firstElementChild.cloneNode(true);
  turn.querySelector(".asked-question").textContent = question;
  const reply = turn.querySelector(".reply");

  welcome.hidden = true;
  form.closest("main").classList.add("chat-started");
  conversation.append(turn);
  questionField.value = "";
  sendButton.disabled = true;
  turn.scrollIntoView({ block: "nearest" });

  let errorMessage;
  try {
    const response = await fetch("/api/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ question }),
    });

    if (response.ok) {
      showReply(reply, await response.json(), turnNumber);
    } else {
      errorMessage = (await response.text()).trim() || "Couldn’t load an answer. Please try again.";
    }
  } catch {
    errorMessage = "Couldn’t load an answer. Please try again.";
  } finally {
    sendButton.disabled = false;
  }

  if (errorMessage) {
    const error = document.createElement("p");
    error.className = "reply-error";
    error.textContent = errorMessage;
    reply.replaceChildren(error);
    if (!questionField.value) questionField.value = question;
  }

  if (document.activeElement === document.body) {
    questionField.focus({ preventScroll: true });
  }
});

function showReply(reply, answer, turnNumber) {
  if (answer.status === "abstain") {
    reply.textContent = "I couldn’t find enough information to answer that.";
    return;
  }
  if (answer.status !== "answer" || answer.paragraphs.length === 0) {
    throw new Error("Unexpected chat response");
  }

  const sources = new Map(answer.sources.map((source) => [source.id, source]));
  const citations = new Map();
  const content = document.createDocumentFragment();

  for (const paragraph of answer.paragraphs) {
    const text = document.createElement("p");
    text.textContent = paragraph.text;

    for (const id of paragraph.citations) {
      // Give each source one number and one panel for this answer.
      if (!citations.has(id)) {
        const number = citations.size + 1;
        const panel = makeSourcePanel(sources.get(id), number);
        panel.id = `source-${turnNumber}-${number}`;
        citations.set(id, { number, panel, buttons: [] });
      }

      const citation = citations.get(id);
      const button = document.createElement("button");
      button.type = "button";
      button.className = "citation";
      button.textContent = `[${citation.number}]`;
      button.setAttribute("aria-label", `Source ${citation.number}`);
      button.setAttribute("aria-controls", citation.panel.id);
      button.setAttribute("aria-expanded", "false");
      button.addEventListener("click", () => {
        citation.panel.hidden = !citation.panel.hidden;
        for (const reference of citation.buttons) {
          reference.setAttribute("aria-expanded", String(!citation.panel.hidden));
        }
        if (!citation.panel.hidden) citation.panel.scrollIntoView({ block: "nearest" });
      });
      citation.buttons.push(button);
      text.append(" ", button);
    }
    content.append(text);
  }

  for (const citation of citations.values()) {
    content.append(citation.panel);
  }
  reply.replaceChildren(content);
}

function makeSourcePanel(source, number) {
  const panel = document.createElement("div");
  panel.className = "source-panel";
  panel.hidden = true;

  const title = document.createElement("p");
  title.className = "source-title";
  title.textContent = `[${number}] ${source.title}`;

  const details = document.createElement("p");
  details.className = "source-meta";
  details.textContent = `${source.source} · ${source.section}`;

  const passage = document.createElement("p");
  passage.textContent = source.text;

  panel.append(title, details, passage);
  return panel;
}
