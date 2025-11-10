# Fix GitHub Issue

Please analyze and fix the GitHub issue: $ARGUMENTS.

Follow these steps:

1. Use `gh issue view` to get the issue details
2. Understand the problem described in the issue
3. Search the codebase for relevant files using Grep and Glob tools
4. Implement the necessary changes to fix the issue
5. Write and run tests to verify the fix
6. Ensure code passes linting and type checking
7. Create a descriptive commit message following project standards
8. Push and create a PR using GitHub CLI

Remember to:
- Use the GitHub CLI (`gh`) for all GitHub-related tasks
- Follow the project's code standards (comments sparingly, clean modular code)
- Run tests after making changes
- Update documentation if needed