# PrivacyLedger

A local-first Python CLI for cataloguing systems, retention windows, and review dates in small teams.

It keeps a simple register in SQLite, provides an advisory retention report, and exports records as CSV. It does not send requests to external services or delete source data automatically.

## Quick start

Requires Python 3.11+.

```sh
python -m privacyledger.cli --db privacyledger.db init
python -m privacyledger.cli --db privacyledger.db add-system --name "Support inbox" --owner "Operations" --retention-days 90
python -m privacyledger.cli --db privacyledger.db report
```

## Design notes

- SQLite database stays on the machine running the CLI
- Dates use UTC ISO-8601 values
- Retention reports are advisory; a person reviews and acts on them
- No personal data should be entered into notes unless the team has approved that use

## Status

Early starter. It is not legal advice, a compliance certification, or a data deletion engine. Add access controls, backups, and jurisdiction-specific review before team use.

## Next steps

- Add import/export validation and signed evidence manifests
- Add role-based access for shared deployments
- Document backup, encryption, and retention policies
