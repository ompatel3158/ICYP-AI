## 2026-07-18 - Adding button focus and disabled states
**Learning:** Adding a basic disabled state styling (`opacity: 0.6` and `cursor: not-allowed`) for buttons improves UX heavily when async interactions are happening. Adding `:focus-visible` to buttons ensures that keyboard users can identify the currently focused element correctly, improving a11y.
**Action:** Always check interactive elements (buttons, inputs) for proper focus, hover, and disabled states. Hook these states up to JS logic like form submissions.
