# Changelog

## 0.1.1

- Send the request deadline in the JSON-RPC envelope so the bundled bridge
  discards expired queued work, including requests with short timeouts.
- Keep ping independent of the UI queue. A timeout cannot undo a running edit.

## 0.1.0

- Add an installable `zbrush-mcp` command with `serve` and `doctor` subcommands.
- Add repeatable CLI unit tests and package build verification.
- Document third-party bridge provenance and repository maintenance rules.
