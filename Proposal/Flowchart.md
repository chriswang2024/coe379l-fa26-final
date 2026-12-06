# Flowchart

```mermaid
flowchart TD
    Visitor(["Visitor question"]) --> Web["Chat UI"]
    Web <-->|"HTTP request<br/>HTTP response"| Server["Python server"]
    Corpus["Portfolio corpus"] -->|"Lexical retrieval"| Server
    Server <-->|"Send question + retrieved passages<br/>LLM drafts answer or abstention"| Model["LLM"]
    Server <-->|"Send JSON + retrieved passage IDs<br/>Lean allows or rejects"| Validator["Lean validator"]
    Web -->|"On success"| Answer(["Display answer or abstention"])
    Web -->|"On error"| Fallback(["Display error message"])
```
