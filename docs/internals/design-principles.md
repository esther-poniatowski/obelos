# Design Principles

- **Neutral vocabulary:** the shared records name no venue, discipline or type of work. A term of peer review, such as *severity*, belongs to the peer-review module.
- **Configurable criteria:** the criteria of an evaluation are data supplied by the user, with their origin. The code contains none.
- **Short field titles:** a title names one concept with a noun and at most two modifiers. It repeats neither its group nor the instances that the concept covers, which belong to the description.
- **Descriptions for every editor:** a description states the meaning of the field in the words of the titles. It names no YAML key and no YAML syntax, since an author can fill the record through a form that hides both. The [usage guide](../guide/usage.md) explains the syntax.
- **Admitted values without a title:** a value receives a title only when its name does not state its meaning. A form would otherwise display the same words twice, such as *not met (not-met)*.
- **Judgment by the evaluator:** a checker reports missing or inconsistent content. No command assigns a verdict or an outcome.
- **Confidential material:** the repository holds invented or published examples only. No example comes from an actual peer review.

The [command-line conventions](cli-conventions.md) state the shared options, the exit statuses and the rules on file operations.
