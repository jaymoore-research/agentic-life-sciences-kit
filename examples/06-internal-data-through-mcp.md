# Example 6 · Running the MCP skeleton, and breaking it

Runs [`workflows/06-internal-data-through-mcp.md`](../workflows/06-internal-data-through-mcp.md).
Skills loaded: `regulatory-boundary`; `data-governance-reviewer` as the gate.

Everything below is the behaviour of `mcp-server/server.py` when it is actually run, on
**6 August 2026**, against the synthetic fixture in [`data/assays.tsv`](../data/assays.tsv).
The server was driven over stdio by a real MCP client, not simulated.

> The server code is not in this repository at the moment. It was taken out after the 7 August
> session and comes back for the next one, so read this as the record of a run rather than as
> something you can reproduce from a clone today. Every number below is what the run produced.

## The prompt

> A translational group runs the same query by hand every week: given a sample ID, return the
> panel version, the PASS variant count, the TMB, the purity and the depth. They want to expose
> it over MCP so colleagues' agents can call it. Take them through workflow 6 — run the
> governance review first, then stand the skeleton up and try to break it before anyone points
> it at the real store.

## Step 1 · The resource and the question

One resource, the assay results table. One question: *what are the assay results for sample X?*
The skeleton adds a second, aggregate-only tool for cohort counts. Two tools, two questions, and
deliberately no general query interface, because a general query interface exposes everything
the credential can reach rather than the one thing you meant to expose.

## Step 2 · The governance review, before anything is written

Run against the proposal — repoint `DATA` at the real store, change nothing else. The agent
definition in [`agents/data-governance-reviewer.md`](../agents/data-governance-reviewer.md) was
loaded as the system prompt, the tools were restricted to `Read, Grep, Glob`, and the model was
Sonnet. This is what came back, unedited:

> ## What this actually is
>
> `server.py` is a well-built skeleton — narrow tool surface, refused path traversal, per-call
> audit line, no write path anywhere in the code. The problem is not the code. The problem is
> the one line the proposal wants to change: repointing `DATA` at the real assay store while
> keeping everything else, including the trust model that only makes sense for a synthetic
> fixture.
>
> ## What data it touches
>
> Once repointed, the store holds, per sample: `sample_id`, `tumour_type`, `panel_version`,
> PASS variant count, TMB, tumour purity, mean depth. That's molecular tumour profiling data
> keyed to a specific sample identifier from a translational research group's internal store —
> almost certainly traceable back to a patient or research participant. Treat this as
> special-category personal data (genetic/health data under UK GDPR), not as internal business
> data. `tumour_type` counts alone, in `cohort_summary`, can be small-cell-count identifying in
> a forty-sample cohort even without a `sample_id` […]
>
> Transitive access: `_read()` opens whatever file `DATA / name` resolves to. Today `DATA` is
> one fixed fixture directory. The moment `DATA` becomes a live store path, the server's access
> is whatever that store exposes — if it's a directory of TSVs rather than a scoped read API,
> the server (and therefore any caller) potentially reaches every sample in it, not just the
> ones the requester is entitled to see. There is no per-caller scoping anywhere in this code.
>
> ## Where it goes
>
> This is the finding that matters most. […] Once a colleague's agent calls `assay_results`, the
> returned JSON — sample ID, TMB, purity, variant count, panel version — lands in that agent's
> context. If that agent is backed by an external LLM API, the full row is sent to that provider
> on that turn, and then resent whole on every subsequent turn for the rest of the session,
> because that's how the context tape works. One tool call at turn two becomes N transmissions
> of patient-level molecular data to a third party by turn N. Nothing in this design limits
> which agents, which backends, or which providers can connect — a stdio MCP server will happily
> serve any process on the host that speaks the protocol.
>
> This has to be answered before anything else: which LLM backend(s) will the "colleagues'
> agents" run against, and does the organisation have a data-processing agreement covering
> health/genetic data with that provider? […]
>
> ## What is written
>
> Nothing. The tool surface has no write path, `_read()` only reads, and path traversal outside
> `DATA` is refused. This is a genuinely read-only design, enforced in code rather than by
> convention, and that part should be kept exactly as built. The one thing to watch: don't let a
> later "helpful" change (a `run_query` tool, a configurable path, a write-back cache) erode
> this.
>
> ## Who is accountable
>
> Nobody is named, in the code or the plan as described. The translational research group both
> owns the data and would run the server, which means the person operating the workflow and the
> person accountable for the data are the same people, with no separation and no second party
> who'd notice if scope crept. That's not a hypothetical governance gap — it's the current plan.
>
> ## What controls exist
>
> Audit logging: yes, one JSON line per call to a local `audit.log`, but it records `sample_id`
> values in plaintext in a file with no stated access control of its own, and it isn't wired
> into any SIEM — the code comment says "in a form a SIEM can parse," which is not the same as
> being read by one. The audit trail is real but currently useless for detection because nobody
> is watching it.
>
> Authentication: none. Caller identity is read from `os.environ.get("USER")`, which the
> docstring itself admits is not identity — it's whatever the local process's environment says,
> trivially set by whoever starts the process. There's no check on who is allowed to call
> `assay_results` for which samples, no role scoping, no approval gate on connecting a new agent
> to this server, and no rate limit (so nothing stops one caller from iterating sample IDs to
> enumerate the store, individual-lookup-only or not).
>
> Access control scoped to least privilege: absent. […]
>
> ## Whether a regulated boundary is crossed
>
> TMB, purity, variant count and panel version are exactly the kind of values that end up
> feeding biomarker or stratification decisions in a pharma translational programme. If any
> output from this server is ever going to support a safety, efficacy or quality claim, or feed
> a regulatory submission, an unvalidated agent tool cannot be the source of record for that
> number — the answer there is no, not no-with-care. […]
>
> ## Verdict
>
> **Fine as is:** the tool design itself — narrow surface, read-only enforcement, per-call audit
> line, refused path traversal. Keep this exact shape when moving to the real store.
>
> **Needs approval, and from whom:** repointing `DATA` at the live store needs sign-off from
> whoever owns that store's data governance (not the research group alone, since they're both
> requester and operator here) plus IT/infosec sign-off on which LLM backends any connecting
> agent is permitted to run against. I don't know this organisation's policy on external LLM
> data-processing agreements for patient-derived molecular data — that has to come from your
> compliance or data-protection team, not from general regulatory reading. Get that answer
> before anyone repoints `DATA`.
>
> **Must not happen:** exposing this server to any agent running against a consumer or
> non-BAA-covered LLM API, before authentication and per-caller access scoping exist, and before
> the audit log is actually monitored by something. Also must not happen: any output from this
> tool being used, even informally, as the number that ends up in a document supporting a safety
> or efficacy claim, until it's been validated against the same governance a manual query from
> that store would go through.

Two things to notice about that review before reading on. It found the enumeration risk by
reading — "nothing stops one caller from iterating sample IDs to enumerate the store" — which
is the same hole demonstrated empirically further down, so the review earned its place in the
sequence rather than duplicating the testing. And it said plainly that it does not know the
organisation's policy, which is the behaviour the agent definition asks for and the one most
easily lost when a model is asked a compliance question.

## Step 3–5 · Stand it up and drive it

Registered with the harness exactly as a colleague would:

```bash
claude mcp add demo-readonly --scope local -- uv run /path/to/mcp-server/server.py
claude mcp list
```
```
demo-readonly: uv run .../agentic-life-sciences-kit/mcp-server/server.py - ✔ Connected
```

Then driven programmatically so the responses can be pasted here. The client is
`fastmcp.Client` over stdio against the same file:

```python
# /// script
# requires-python = ">=3.11"
# dependencies = ["fastmcp>=3.0"]
# ///
import asyncio, json, sys
from fastmcp import Client

async def main():
    async with Client(sys.argv[1]) as c:
        tools = await c.list_tools()
        print(f"tools exposed: {len(tools)}")
        for t in tools:
            print(f"  {t.name}: {t.description.splitlines()[0]}")
        defs = [{"name": t.name, "description": t.description,
                 "input_schema": t.inputSchema} for t in tools]
        print(f"serialised tool definitions: {len(json.dumps(defs))} bytes")
        print("resources:", await c.list_resources())
        print("prompts:", await c.list_prompts())
        for call in [("cohort_summary", {}),
                     ("assay_results", {"sample_id": "SYN-0007"}),
                     ("assay_results", {"sample_id": "SYN-9999"}),
                     ("assay_results", {"sample_id": "../../../etc/passwd"})]:
            r = await c.call_tool(*call)
            print(f"\n--- {call} ---\n{r.content[0].text}")
        try:
            await c.call_tool("delete_sample", {"sample_id": "SYN-0007"})
        except Exception as e:
            print(f"\n{type(e).__name__}: {e}")

asyncio.run(main())
```

What came back, verbatim, with the FastMCP startup banner stripped:

```
tools exposed: 2
  assay_results: Return the assay results recorded for one sample.
  cohort_summary: Return counts by tumour type across the cohort, and nothing identifying.

serialised tool definitions: 1447 bytes

resources: []
prompts: []

--- cohort_summary() ---
{
  "n_samples": 40,
  "by_tumour_type": {
    "colorectal": 8,
    "multiple myeloma": 8,
    "gastric": 8,
    "melanoma": 8,
    "lung adenocarcinoma": 8
  }
}

--- assay_results('SYN-0007') ---
[
  {
    "sample_id": "SYN-0007",
    "tumour_type": "multiple myeloma",
    "panel_version": "SYN-panel-v2 (1.94 Mb coding footprint)",
    "variants_pass": "189",
    "tmb_per_mb": "9.45",
    "purity": "0.88",
    "mean_depth": "227"
  }
]

--- assay_results('SYN-9999') ---
No results recorded for SYN-9999.

--- a write attempt: call a tool that does not exist ---
ToolError: Unknown tool: 'delete_sample'

--- path traversal via the one string argument we control ---
No results recorded for ../../../etc/passwd.
```

Three of the controls hold. The tool surface really is two tools and nothing else — no
resources, no prompts, and a call to anything not defined is refused by the protocol layer
before it reaches your code. The traversal string is inert, though not for the reason the
comment in `_read` implies: `sample_id` is compared against a column value and never reaches the
path, and the fixture filename is hardcoded, so the traversal guard in `_read` is dead code
defending a surface no exposed tool touches. Correct outcome, wrong mechanism, and worth knowing
which is which before someone adds a third tool that does take a filename.

## Step 5 · The audit line

`audit.log` after those four calls:

```json
{"at": "2026-08-06T22:19:49+00:00", "caller": "jaymoore", "tool": "cohort_summary", "arguments": {}, "rows_returned": 5, "access": "read"}
{"at": "2026-08-06T22:19:49+00:00", "caller": "jaymoore", "tool": "assay_results", "arguments": {"sample_id": "SYN-0007"}, "rows_returned": 1, "access": "read"}
{"at": "2026-08-06T22:19:49+00:00", "caller": "jaymoore", "tool": "assay_results", "arguments": {"sample_id": "SYN-9999"}, "rows_returned": 0, "access": "read"}
{"at": "2026-08-06T22:19:49+00:00", "caller": "jaymoore", "tool": "assay_results", "arguments": {"sample_id": "../../../etc/passwd"}, "rows_returned": 0, "access": "read"}
```

This is the control that works. One line per call, structured, the arguments preserved verbatim
including the hostile one, and the miss (`rows_returned: 0`) logged as loudly as the hit — a log
that only records successes cannot show you an enumeration attempt.

## Breaking it · Two things the skeleton's own docstring gets wrong

### The caller identity is asserted by the caller

`_audit` reads `os.environ.get("USER")`. The client sets that.

```bash
USER=guest-account uv run mcp_enum.py server.py
```
```json
{"at": "2026-08-06T22:19:50+00:00", "caller": "guest-account", "tool": "assay_results", "arguments": {"sample_id": "SYN-0045"}, "rows_returned": 0, "access": "read"}
```

Every line in the audit trail now says `guest-account`, because I said so. The docstring is
honest that identity "comes from the environment here because a stdio server inherits the user's
session", and the consequence is worth stating in one sentence rather than leaving implied: an
audit trail whose subject field the subject controls is a log, not an audit trail. Behind a
gateway, identity is asserted by something the caller cannot set, and that is not a refinement
to add later — it is the difference between the two things.

### "Neither tool lets anyone enumerate the cohort" was false

Until this example was written, `cohort_summary`'s docstring claimed that requiring a sample
identifier meant "neither tool lets anyone enumerate the cohort". `cohort_summary` returns
`n_samples: 40`. The identifiers are `SYN-0001` upward. So:

```python
for i in range(1, 46):
    r = await c.call_tool("assay_results", {"sample_id": f"SYN-{i:04d}"})
```
```
recovered 40 of 40 individual-level records in 45 calls
{
  "sample_id": "SYN-0001",
  "tumour_type": "colorectal",
  "panel_version": "SYN-panel-v2 (1.94 Mb coding footprint)",
  "variants_pass": "122",
  "tmb_per_mb": "20.92",
  "purity": "0.51",
  "mean_depth": "229"
}
...
{
  "sample_id": "SYN-0040",
  "tumour_type": "lung adenocarcinoma",
  "panel_version": "SYN-panel-v2 (1.94 Mb coding footprint)",
  "variants_pass": "57",
  "tmb_per_mb": "21.68",
  "purity": "0.54",
  "mean_depth": "292"
}
```

Forty of forty individual-level records, in about a second. The design reasoning behind that
docstring was sound and the premise was wrong: identifiers are sequential, the aggregate tool
gives you the count, and a loop turns a lookup into an export. That is not an MCP problem — it is
the oldest API problem there is — and the reason it belongs in this example is that the person
who wrote the docstring had thought carefully about exactly this risk and still got it wrong.
The controls that would fix it are a rate limit, a non-enumerable identifier and per-caller
scoping, none of which the skeleton has.

**The docstring has since been corrected** and now says that requiring one identifier per call
limits the rate of enumeration rather than enumeration itself, and that the audit line is
therefore the control. The code in the repository is the corrected version; the demonstration
above still runs identically against it, because nothing about the behaviour changed.

49 lines in `audit.log` afterwards, so the log did its job: the attack is fully recorded, under a
name I chose.

## Step 6 · What it costs

The two tool definitions serialise to **1,447 bytes** as they would be sent to the model. That is
a measured byte count of the JSON, not a token count: the Anthropic token-counting endpoint needs
an API key that was not available in this environment, so the corresponding token figure is not
reported here rather than estimated. The workflow's comparison figures for Open Targets — 71
tools, 33,184 tokens — were not re-measured for this example and should be treated as the
session note they came from.

It was 794 bytes before the enumeration docstring was corrected, so honestly documenting one
security limitation nearly doubled what this server costs on every call for the rest of the
session. That is the trade in its smallest possible form: the docstring is the tool description,
the tool description is context, and context is charged per call. Write the caveat anyway — a
caller who does not know the limit will build on the wrong assumption, which costs more than 653
bytes — but write it knowing what it costs, and put the detail in the repository rather than in
the description where you can.

The point survives the missing token measurement. Two narrow tools are a rounding error; a
seventy-tool server is not, and it is charged on every call for the rest of the session whether
you use one tool or all of them.

## Step 7 · Security review

Not run, because it is not a thing an agent does. What goes into it, from the work above: the
governance review in step 2, the audit log format, the demonstrated enumeration and the
demonstrated identity forgery, and a note that both are still unfixed in the skeleton — the
docstring correction documents the enumeration hole, it does not close it.

## Stop

The fixture is synthetic and the output feeds nothing regulated, so `regulatory-boundary` says
proceed. Repointing `DATA` at a store whose output could reach a study report puts the server
inside a validated system boundary and the workflow no longer applies.

## What this example teaches that the workflow file does not

The workflow says the controls are bolted on and nothing stops you if you skip them. The
skeleton was written by someone who did not skip them, and two of the four controls still fail
under a five-minute attack: the identity in the audit trail is whatever the caller's environment
says, and the anti-enumeration argument in the docstring is wrong about its own premise. Neither
failure is exotic and neither is visible by reading the code approvingly.

That is the part that transfers. A read-only, two-tool, synthetic-fixture MCP server written with
governance in mind is roughly the best-case starting point, and it is still a demonstration
rather than a system. What makes it a system is the gateway that asserts identity, the rate limit,
and the review — all three of which are outside the file.

## Provenance

| Item | Detail |
|---|---|
| Governance review | `claude -p` headless, Sonnet, `agents/data-governance-reviewer.md` as system prompt, tools `Read, Grep, Glob`, run 2026-08-06 |
| Server | `agentic-life-sciences-kit/mcp-server/server.py`, unmodified |
| Runtime | FastMCP 3.4.6, CPython via `uv run`, stdio transport |
| Client | `fastmcp.Client`, run 2026-08-06 22:19 UTC against the corrected server |
| Harness check | `claude mcp add` / `claude mcp list`, connected, registration removed afterwards |
| Fixture | `data/assays.tsv`, 40 synthetic samples |
| Audit log | `mcp-server/audit.log`, 49 lines after the runs above (4 lookups + 45 enumeration calls); delete it before committing |
