# Lessons

- Verify that quality gates actually execute, not just that the script exists.
  `npm run lint` was defined but ESLint 9 had no flat config, so it never ran and
  hid latent issues. Run every gate (lint included) during each subtask verification.

- When refactoring a component used by a test, update the test in the same change.
  Splitting the sidebar into `Sidebar` + presentational `ChatList` required moving
  the existing test target from `ChatList` to `Sidebar`.
