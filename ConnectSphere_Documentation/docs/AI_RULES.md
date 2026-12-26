# AI Coding Rules

## Before coding
1. Read every project documentation file.
2. Inspect the existing repository and identify its current state.
3. Summarize the architecture and implementation plan.
4. Identify conflicting or missing requirements before making assumptions.

## While coding
- Follow the documented stack and architecture.
- Preserve working code and existing features.
- Make focused, incremental changes.
- Do not rewrite the project without a clear technical reason.
- Do not add unrelated features.
- Do not introduce paid services or unnecessary dependencies.
- Do not hardcode credentials or secrets.
- Do not bypass authentication, CSRF or permissions.
- Do not trust client-supplied ownership, counts or identity.
- Keep code readable and modular.
- Update documentation when implementation decisions change.

## Testing
- Run relevant tests after each major feature.
- Run the full test suite before completion.
- Fix regressions before moving on.
- Report exact commands and actual outcomes.
- Never claim a test passed if it was not run.

## Completion
Provide a feature-by-feature status, known limitations, security findings, test results and exact local run instructions. Clearly distinguish implemented, partially implemented and not implemented functionality.
