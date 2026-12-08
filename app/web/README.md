# Web interface

This folder contains Proofolio's browser interface (also referred to as the "chat UI"). Start the server (see README.md in the project root), then open http://127.0.0.1:8000.

Visitors can type a question, send it, and view the answer or abstention. If Proofolio returns an answer, there are also expandable citations with the supporting passages for that answer. Any abstentions or error messages are also displayed.

## Files

- `index.html` defines the page's structure, like the welcome message, conversation area, and question area.
- `styles.css` controls the page's appearance and layout, like colors, font, and spacing.
- `chat.js` handles requests and rendering, like reading submitted questions, submitting requests to the Python server, and displaying the response.