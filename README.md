# OSINT Community Toolkit

Open-source tools and practical documentation for reproducible, ethical public-interest research. A companion project intended for the **OSINT Open Source Intelligence** Facebook community ([group](https://www.facebook.com/groups/116834925019782/)), which had more than 6,600 members when this project was proposed in December 2026.

This repository starts from the community's interest in open-source intelligence and Andrew Haynesworth III's public-records research workflow: source-first documentation, dated evidence, change detection, and distinguishing official statements from independent analysis. The software is newly developed; the history and membership of the Facebook community are not evidence of repository adoption.

## What's available

- [Evidence manifest CLI](evidence.py): record a locally obtained document's source, observation time, SHA-256 and byte length; verify local copies; compare two observations.
- [Research workflow](docs/research-workflow.md): an open, auditable method for investigating institutions and public records.
- [Software and source catalog](docs/resources.md): curated starting points for data cleaning, geographic analysis, and municipal records.
- [Contributing](CONTRIBUTING.md): issue triage, reproducible bug reports and review rules.
- [Roadmap](docs/roadmap.md): planned work, clearly distinct from current functionality.

## Quick start

Requires Python 3.10+; no dependencies or network access needed. Run from the repository root.

```sh
python evidence.py capture examples/agenda.txt --source https://example.org/agenda --title "Synthetic agenda" --output example.json
python evidence.py verify examples/agenda.txt example.json
python evidence.py capture examples/agenda-revised.txt --source https://example.org/agenda --title "Synthetic revised agenda" --output revised.json
python evidence.py compare example.json revised.json
python -m unittest discover -s tests -v
```

These example records are fabricated for testing only. The tool hashes bytes; it does not authenticate original sources, detect specific textual edits, infer intent, or prove a chain of custody. It does not download files, scan networks, collect personal data or query social-media accounts.

## Scope and community

We prioritize public records, open data, independent verification, civil liberties, and transparent research for journalists, researchers, and community members. Contributions should focus on institutions, datasets, software, and methods rather than identifying or tracking private people. Do not publish private group posts, personally identifying data, credentials, or restricted material here. See [community conduct](CODE_OF_CONDUCT.md).

The maintainer can use public issues and pull requests to track work independently of private Facebook discussions. This is a new project, not a claim of prior repository releases or verified active external contributors.

## License

The original code and original documentation in this repository are available under the [MIT License](LICENSE). Linked third-party tools and public records retain their own terms.
