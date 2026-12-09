# Reviewer guide — packages prepared, no approvals applied

This directory contains the actual current source images, call/import inventories and
reviewed authority rows. The 15 reachable cases also contain exact SHA256-verified reviewed
images recovered from Git and reviewed-to-current unified diffs. Review JSON explicitly
marks every case NOT_REVIEWED. Syntax call inventories include reads and non-filesystem
methods; they are navigation aids, not proof of mutation or custody.

Review order:
1. D1: decide who reviews and whether exact historical diffs suffice for the 15 reachable
   cases. Four line-ending-only claims still require an explicit normalization policy.
2. Review the shared guarded projection owner and six callers; specify whether acceptance
   of the shared owner covers all six exact caller routes. Imports alone prove nothing.
3. Commission fresh complete reviews for the 53 unavailable-baseline pins. HEAD must not
   be substituted as their reviewed source. Review error/cleanup paths and transitive I/O.
4. Review the two grant cases against current source and current observed-behavior evidence.
   Existing observation artifacts are input evidence, not a reviewer or grant activation.
5. D2: decide custody for the actual 55 remaining producers. Start with shared publication
   helpers. The historical 53-case list omitted the three formerly never-audited producers
   and included one path no longer in the producer population. The index records the exact
   disjoint 131-producer reconciliation and retains all historical packages.
6. D6/D7 drafts are provided for the index admission and graph route acceptance. They are
   not minted admissions, stage approvals, accepted routes, or executed publication commands.

For any acceptance, record an accountable reviewer/owner identity, decision timestamp,
exact source/helper hashes, inspected effects and destinations, lifecycle/concurrency
contract, supporting positive/negative evidence, decision scope and rationale. Any source
change after this snapshot requires drift checking and appropriate renewed review. Apply
accepted authority only through the canonical mechanism after owner/stage requirements are
met. No package changes a pin, grants custody, refreshes a projection or removes a blocker.

The admission draft names all three exact write roots required by the live guarded owner:
registry, runtime-core and resource-lifecycle. A repository-root scope is insufficient.
Do not publish or regenerate the index during open intake. No activation command in these
drafts is ready to run: the admission ID and owner/stage decisions intentionally remain absent.
