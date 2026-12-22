# Changelog

## 0.2.0

- Change the default local port to 9877 for the bundled ZBrush bridge and
  server, leaving Blender on 9876. Upgrade both components together and
  check explicit overrides in both processes.
- Use the server settings for CLI and PowerShell diagnostics by default.
  Explicit doctor arguments still take precedence.

## 0.1.1

- Send the request deadline in the JSON-RPC envelope so the bundled bridge
  discards expired queued work, including requests with short timeouts.
- Keep ping independent of the UI queue. A timeout cannot undo a running edit.

## 0.1.0

- Add an installable `zbrush-mcp` command with `serve` and `doctor` subcommands.
- Add repeatable CLI unit tests and package build verification.
- Document third-party bridge provenance and repository maintenance rules.
