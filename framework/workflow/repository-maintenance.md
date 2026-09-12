# Repository maintenance

I keep series-specific creative authority in `series/<id>/bible/`, structured settings in
`series.yaml`, continuity in `canon/`, plans in `arcs/`, and episode artifacts in their episode folder.
I change prose and overlapping YAML in the same commit. Proposed future events are not accepted facts.

I keep shared process in `framework/workflow/`, grammar and story taxonomies in `framework/`, stage
instructions in `prompts/`, scaffold sources in `templates/scaffold/`, and optional human/agent
bible forms in `templates/authoring/`. I preserve historical `packets/` without rewriting their links.
I generate indexes with `drama index`; I never maintain competing hand-edited production boards.

When moving a file I update active links, loader paths, fixtures and documentation, then run tests
and `drama validate`. A file move must not silently drop a rule from generated writing briefs.
