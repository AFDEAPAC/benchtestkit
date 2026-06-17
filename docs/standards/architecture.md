# Architecture Standard

BenchtestKit follows **The Clean Architecture** (Robert C. Martin). This
document adapts its single load-bearing rule — *The Dependency Rule* — to this
project. It is self-contained so the project can be used and open-sourced
independently.

> Source of the underlying principles: Robert C. Martin, *The Clean
> Architecture*, 2012. <https://blog.cleancoder.com/uncle-bob/2012/08/13/the-clean-architecture.html>

## The Dependency Rule

Source-code dependencies point **inwards only**. An inner layer must never name
anything declared in an outer layer (no function, class, variable, or data
format defined further out). Data crossing a boundary is a simple structure
owned by the inner layer — never a framework-shaped object.

## Layers (inner to outer)

1. **Domain (innermost).** The result schema (`ResultRecord`, units, run
   metadata) and the `Benchmark` interface contract. Pure data structures and
   abstractions. No I/O, no subprocess, no CSV, no third-party framework.
2. **Use cases.** Orchestration policy: select benchmarks, run them, collect
   results, apply regression. Depends only on the domain layer and on the
   abstract ports below — never on a concrete adapter.
3. **Interface adapters.** Convert between the domain form and the outside
   world: output parsers (raw text -> `ResultRecord`), CSV writers, regression
   backends, the CLI. They depend inwards on the domain/use-case layers.
4. **Frameworks & drivers (outermost).** Concrete details: `subprocess`, the
   filesystem, vendored native binaries, the future Kish client, third-party
   libraries. Mostly glue.

## Ports (cross dependencies via inversion)

When an inner layer must trigger work that lives further out (e.g. the runner
needs to persist a result, or apply regression), it depends on an **abstract
port** defined inward, and the outer layer provides the implementation. Concrete
ports in this project:

- `Benchmark` — implemented by each plugin under `benchmarks/`.
- `RegressionBackend` — implemented by `none` / `local` / `kish`.
- `ResultWriter` — implemented by the CSV writers.

The `runner` (use case) references only these abstractions, so adding a new
benchmark, a new output format, or the Kish regression backend never edits the
core.

## Project rules derived from the above

- `benchtestkit/core/` MUST NOT import from `benchtestkit/io/`,
  `benchtestkit/regression/` concrete modules, `benchmarks/`, or any third-party
  framework beyond the domain's data-modelling library.
- A benchmark plugin depends on the core's abstractions; the core never imports
  a specific plugin. Plugins are discovered through the registry, not hard-wired.
- Regression backends sit behind `RegressionBackend`. Swapping `local` for
  `kish` is a new adapter, not a change to results or plugins.
- Data crossing boundaries is the standardized `ResultRecord` (see
  [`result-schema.md`](result-schema.md)), never a `DataFrame`, a CSV row, or a
  vendor-specific structure.
- The benchmark workload itself (the measured command, its parameters, env)
  is a *detail* and lives at the edges (config + optional thin bash), so the
  measured behaviour can be preserved verbatim while the orchestration evolves.

## Testability consequence

Because policy does not depend on details, parsers, regression logic, and the
runner are unit-testable without a GPU, without containers, and without writing
real files — exactly the property this rewrite exists to gain.
