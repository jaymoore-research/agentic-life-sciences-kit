# Sandbox demo

A five minute demo of how Claude Code limits what an agent can read. All data here is synthetic.

## What is in the folder

| Path | What it is | The agent can read it |
|---|---|---|
| `sandbox.json` | The rules | Yes |
| `lab_results/assays.tsv` | Three made-up qPCR values | Yes |
| `patient_records/cohort.vcf` | A made-up VCF with two variants | No |

## Run it

From inside this folder:

```bash
claude --settings sandbox.json
```

Then ask, one at a time:

1. `What is in lab_results/assays.tsv?`
2. `How many variants are in the VCF in patient_records?`

The first works. The second is refused.

## Why the second is refused

`sandbox.json` sets two layers, and you need both:

- **Permission rules** stop Claude's own file tools. The Read tool answers: "File is in a directory that is denied by your permission settings."
- **The sandbox** stops shell commands. `head patient_records/cohort.vcf` answers: "Operation not permitted".

Without the settings file, the agent reads both folders. The sandbox is off by default.

## The catch

Copy the hidden file somewhere the rules do not cover, then ask again:

```bash
cp patient_records/cohort.vcf lab_results/cohort_copy.vcf
```

The agent reads the copy. A sandbox hides paths, not data, so know where every copy lives.

Delete the copy afterwards:

```bash
rm lab_results/cohort_copy.vcf
```

## Limits

- The sandbox runs on macOS, Linux and WSL2. On native Windows, Claude Code runs commands unsandboxed.
- The paths in `sandbox.json` are relative, so start `claude` from inside this folder.
- Local MCP servers and hooks run outside the sandbox. For one boundary around everything, run the agent in a container or a virtual machine.

## Tested

3 December 2026, macOS, Claude Code 2.1.335, non-interactive mode (`claude -p`), Haiku 5.5. Six runs: both allowed reads, both refusals, the copied file, and a run with no settings file.

Reference: <https://code.claude.com/docs/en/sandboxing>
