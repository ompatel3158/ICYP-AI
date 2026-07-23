## 2024-07-23 - Focus states and loading indicators
**Learning:** Custom UI elements like buttons and list items often lack default browser focus styling, which hinders keyboard accessibility. Additionally, relying solely on text changes for loading states can lead to double submissions if the button itself isn't disabled.
**Action:** Ensure all interactive elements have a clear `:focus-visible` state. Always use native `disabled` attributes for buttons during async operations to provide both visual feedback and functional protection against double clicks.
