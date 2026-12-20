# Troubleshooting

## UNKNOWN for an unloaded target

The observer inspects modules that the process actually loaded. Run tests that exercise the target and inspect the report scope.

## A child module is MISMATCH

Inspect the reported file path and distribution manifest. Configure installed, source or editable expectations explicitly.

## Namespace parent remains UNKNOWN

A namespace can have multiple contributors. Inspect the concrete child origins rather than inferring one parent file.

For a reproducible issue, include the installed version, relevant options, expected behavior and a small synthetic input.
