# Notes

## Purpose
Users keep notes on a case.

## Requirements

### Requirement: The system MUST store a note on a case (NOTE-1)

The system MUST store a note on a case.

#### Scenario: A note is saved
- GIVEN a case
- WHEN a user adds a note
- THEN the note is stored

### Requirement: Notes carry their author (REQ-NOTES-14)

The system MUST record who wrote a note.

#### Scenario 2: The author is shown
- GIVEN a note
- WHEN notes are listed
- THEN each shows its author

## Migration

The legacy form, quoted, is not a heading:

```markdown
### REQ-NT-001: Old form
```
