# Templates

`scaffold/*.md.j2` are the live Jinja sources used by `drama new-series` and `drama new-episode`.
The tooling supplies schema-validated data and framework beat definitions. Editing these files changes
future scaffolds; it does not rewrite existing episodes. Missing templates fail with a named error.

`authoring/*.md` are optional forms for an agent creating or enriching bible documents. They are not
another episode pipeline. For episodes I use the generated artifacts and `prompts/` stage instructions;
the authoring beat and continuity forms are reference worksheets, not parallel production records.

I keep canon out of shared templates and place show-specific rules in the series bible.
