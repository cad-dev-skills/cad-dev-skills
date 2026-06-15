# Security Policy

## What this package installs

`cad-dev-skills` is a CLI tool that copies skill files (Markdown documents) into agent skill directories on your local machine (`.claude/skills`, `.github/skills`, `.cursor/skills`, `.agents/skills`, and their user-scope equivalents). It does not execute geometry code, make network requests at install time, or write outside the target skill directory.

**Review before installing.** Skill files are read by AI coding assistants as instruction context. Inspect the contents of `skills/` before copying them into an agent's load path, particularly in environments where the agent has broad file-write or shell-execute permissions.

## Supported versions

Only the latest release receives security fixes.

## Reporting a vulnerability

If you find a security issue — for example, a skill file that could cause an AI assistant to produce unsafe code, a CLI path-traversal bug, or a schema that enables unsafe data injection — please report it privately:

1. **Do not open a public GitHub issue.**
2. Contact [Siddhesh Parab](https://github.com/aiwithsiddhesh) via GitHub private message, or use [GitHub private vulnerability reporting](https://docs.github.com/en/code-security/security-advisories/guidance-on-reporting-and-writing/privately-reporting-a-security-vulnerability) if enabled on this repository.
3. Include: the affected file(s), a description of the impact, and steps to reproduce.

You will receive a response within 7 days. Critical issues will be patched and disclosed within 30 days.
