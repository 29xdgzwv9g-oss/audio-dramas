# Change checklist

I classify a change as creative canon, workflow, tooling or episode work. I read the owning files,
update their direct consumers, then regenerate indexes if the source data changed.

For canon I synchronize prose and YAML, retire contradictory active instructions and inspect a
generated brief. For tooling I add regression coverage for the behavior at risk. For episode work
I preserve approval gates and extract continuity only from the actual draft. I do not revise old
scripts or historical packets to disguise a change in authorial direction.

I run `pytest` and `drama validate`, report remaining creative risks separately from mechanical
checks, and submit a reviewable branch. I never record an approval the creator has not given.
