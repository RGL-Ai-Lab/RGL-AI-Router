![RGL AI Router](docs/banner.svg)

# RGL AI Router
**Route by evidence. Respect limits.**

[Polski](README.pl.md) · [MIT](LICENSE) · [Validation](docs/VALIDATION.md)

A provider-agnostic route planning library with evidence-based ranking, cooldowns and conservative cost bounds.

![Illustrated evidence flow](docs/flow.svg)

## Quick start

Python 3.9+, standard library only.

    git clone https://github.com/RGL-Ai-Lab/RGL-AI-Router.git
    cd RGL-AI-Router
    python3 router.py examples/routes.json --now 100

The bundled example is synthetic; explicit time makes it reproducible. For actual inputs omit --now. Inspect the example schema and tests before integration.

## Scope and limitations

Pure policy layer, not a hosted LLM proxy. It never calls providers or stores keys. Costs are caller-provided integer micro-units in one currency, not live pricing. A plan is not a reservation in a shared ledger; callers must enforce actual budgets, concurrency and no-replay after uncertain delivery. Evidence must describe comparable workloads.

## Tests

    python3 -m unittest -v

Version 0.1.0 — standalone extraction, not the private RGL production system.

[RGL Open Source](https://github.com/RGL-Ai-Lab) · [YouTube](https://www.youtube.com/channel/UCF1jxJh6JCfRQazdSQlh79g) · [Patronite](https://patronite.pl/retrogaminglab)
