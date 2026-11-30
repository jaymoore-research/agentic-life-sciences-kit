# Workflow 6 · Exposing an internal resource, properly

**When you use it.** You query something internal by hand every week and you want colleagues'
agents to reach it without anyone touching the underlying store.

**Skills loaded.** `regulatory-boundary`, and `data-governance-reviewer` as the gate.

**Read this first.** The query travels to the data rather than the data travelling out. One team
maintains the server and holds the credentials, controls exactly what is exposed, and everyone
else calls it. That is the whole idea and it is a good one, and it is also the point at which a
demonstration becomes a security incident if you skip the middle of this workflow.

## The sequence

1. **Name the resource and the question** it answers. One tool that answers one question beats a
   general query interface, because the general one exposes everything.
2. **Run `data-governance-reviewer` before writing anything.** What classification is the data,
   does it leave the boundary, who owns it, what is written. Get the answer to "must not happen"
   before you get attached to the design.
3. **Design the tool surface as read-only,** enforced in configuration and not by intention.
   Scope it to the narrowest query that answers the question.
4. **Build against a copy or a synthetic fixture,** never against production. The skeleton this
   workflow was written against did exactly that, and example 6 records what it did.
5. **Instrument it.** Every tool call logged with the caller identity, the arguments and the
   rows returned, in a form your existing audit systems can already read. An MCP transaction has
   to be as auditable as a human one.
6. **Count what it costs.** A server's tool definitions are sent on every call for the rest of
   the session. Open Targets adds 71 tools and 33,184 tokens, taking an empty session's floor
   from 41,088 to 74,272 before anybody types. The tool you use twice costs the same as the tool
   you use constantly, so expose few tools deliberately.
7. **Then, and only then, take it to security review** with the audit trail and the governance
   review already in hand.

## Where it goes wrong

Between steps 1 and 3, when it is working on a laptop and pointed at something real. Nothing
about MCP provides access control, audit or approval; those are bolted on, and if you do not
bolt them on, nothing stops you.

## Stop

If the resource's output could feed a regulated record, the server is inside the validated
system boundary and this workflow does not apply. Escalate instead.
