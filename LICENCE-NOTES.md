# Why Apache 2.0, and why the licence is not the hard part

## The recommendation

Apache License 2.0 for the code and text in this repository, paired with a Developer Certificate
of Origin sign-off on every contribution rather than a signed Contributor Licence Agreement.

## Why not MIT

MIT is the reflexive choice and it is close to right here, but it is missing the one clause that
matters for this audience, which is an explicit patent grant. Apache 2.0 gives every contributor
and every user of the repository an express, irrevocable licence to any patent claims the
contributor holds that are necessarily infringed by their contribution, and it includes a
patent-retaliation clause, so if you sue someone over patents for using this work your own
licence to it terminates.

That distinction is close to irrelevant for a hobby project. It is not irrelevant for scientists
at a pharmaceutical company contributing workflow instructions that sit near, and sometimes describe,
patentable subject matter such as target validation logic, biomarker denominators and variant
classification criteria. Apache 2.0 is the licence a pharmaceutical company's legal team already
has a settled position on, precisely because it addresses the risk they are paid to worry about.
MIT does not raise that question, which sounds simpler and is only silence on it.

## Why not a copyleft licence

GPL-family licences would give a pharma legal team an immediate and correct reason to say no,
because copyleft's obligation to relicense derivative work is the fastest way to make an internal
tool's use of this kit a question for legal rather than a normal engineering decision. Nothing
about a teaching kit needs that property, and the cost, which is that every future internal
adopter has to route through legal before use, is not worth what it would buy.

## The part the licence text does not solve

The licence on the repository governs what happens to a contribution once it is in. It says
nothing about whether the person contributing was allowed to, and that is the actual gate here
rather than the choice of licence.

An industry scientist's employment agreement almost certainly already assigns work-related
inventions, and quite possibly work-related written material, to their employer. That is standard for a
pharmaceutical company and has nothing to do with this project, but it means that before any of
an attendee can put a skill describing an internal workflow into a public repository under
any licence, the true prerequisite is that their employer's own IP and open-source policy permits it. The
repository's licence choice does not create that permission and cannot substitute for it.

Concretely, a contribution needs to have gone through whatever internal open-source or IP
clearance process their employer already runs, since most pharmaceutical companies have one even if it is
small, and the content itself needs to have been written in the abstract, giving the situation
and the rule rather than the compound, the target, the assay or anything that identifies a live
programme. `CONTRIBUTING.md` and `skills/regulatory-boundary/SKILL.md` say this from the content
side, and this file is the licensing reason it is true rather than a house preference.

## Why a DCO rather than a CLA

A CLA is the heavier, more correct instrument for a project a company depends on and needs firm
IP indemnities from. It is disproportionate for a teaching kit with a handful of contributors
and no counterparty legal team, because it requires standing paperwork this project has no
mechanism to collect, store or enforce.

A DCO is a single line added to each commit, `Signed-off-by: Name <email>` via `git commit -s`,
certifying that the contributor wrote the material or otherwise has the right to submit it under
the project's licence. It is the mechanism the Linux kernel and most large open source projects
use for exactly this problem, and it puts the responsibility for having checked with one's own
employer where it belongs, on the contributor, at the moment they commit, with a paper trail if
the question is ever raised. Add a `DCO` check to branch protection if this repository moves
under an organisation account, since `git commit -s` is sufficient for now.

## What to actually do

1. Put the Apache 2.0 text in `LICENCE`, which is done in this repository, with the copyright
   line updated to whoever is legally the owner of this repository going forward.
2. Ask contributors to sign off commits with `git commit -s` and mention this once in
   `CONTRIBUTING.md`, which is also done.
3. Do not treat either of the above as having solved the employer-permission question. That one
   is the employer's to answer rather than this repository's, and it should be answered before the
   first external contribution rather than after.
