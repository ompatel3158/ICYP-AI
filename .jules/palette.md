## 2024-07-25 - Prevent double submission and add a11y focus states
**Learning:** Users lack visual feedback and might double submit during async operations. Focus indicators and ARIA labels are necessary for a11y.
**Action:** Added disabled states to inputs and buttons during API calls, focus-visible outlines for keyboard nav, and ARIA labels for icon/toggle buttons.