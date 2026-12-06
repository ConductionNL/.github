---
status: done
---
# Reports

## Requirements

### Requirement: Monthly report

**Status:** Implemented

The monthly report is built by `ReportService::buildMonthly()` in `lib/Service/ReportService.php`.

#### Scenario: Build the report

- **GIVEN** a month with closed cases
- **WHEN** the report runs
- **THEN** it lists every closed case
