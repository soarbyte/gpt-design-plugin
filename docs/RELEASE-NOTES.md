Install GPT Design using Codex's built-in GitHub marketplace support:

```sh
codex plugin marketplace add soarbyte/gpt-design-plugin
codex plugin add dev-1bf05286a2748191985c18c47a3b472b@gpt-design
```

No separate installer or Python runtime is required for users.

Assets contain a portable plugin ZIP and its SHA-256 checksum for compatible
hosts. The ZIP's root directory matches the internal manifest name. These
assets are not an OpenAI directory submission.

The hosted canvas still requires server sign-in. Account eligibility, regional
availability, and host UI support continue to apply. A separate model API key
is not required. This release does not install a local backend or publish
mockups as production websites.
