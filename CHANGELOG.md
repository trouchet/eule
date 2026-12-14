# Changelog

All notable changes to this project will be documented in this file.

## [2.0.0] - 2026-12-14

First release since 1.4.0: it also ships the changes listed under 1.5.0, which was
never published to PyPI.

### Breaking changes
- **Python 3.11 or newer is required** (was 3.9). `interval-sets`, behind the `interval`
  extra, only supports Python 3.11+, and the package no longer imported on 3.9.
- **Clustering is opt-in and never changes the diagram.** `Euler(sets)` and `euler(sets)`
  no longer turn clustering on above 30 sets: `use_clustering` is `False` unless you ask
  for it. With `use_clustering=True`, `esets` is the exact diagram and clustering only
  adds analysis (`clustering`, `metrics`, bridge sets, per-cluster local diagrams).
- **`ClusteredEuler.as_euler_dict(flatten=True)` and `to_euler()` return the exact
  diagram of the original sets.** They never contain cluster-prefixed keys
  `(cluster_id, region)` any more. `as_euler_dict(flatten=False)` still returns the
  local cluster diagrams with those keys.

### Migrating from 1.x
- Inputs with more than 30 sets: results change, because they are now correct (1.x
  duplicated elements shared across clusters and dropped cross-cluster regions).
  Nothing to change in your code; drop `use_clustering=False` workarounds if you had them.
- If you read `e.cluster_diagrams` or `e.clustering` without passing
  `use_clustering=True`, pass it now: they are `None` otherwise.
- If you handled cluster-prefixed keys from `as_euler_dict(flatten=True)`, that code
  can go: keys are plain region tuples.

### Fixed
- **Clustering no longer changes the diagram.** `euler()` and `Euler` enabled clustering
  automatically above 30 sets and built the diagram cluster by cluster, so elements shared
  by sets in different clusters were duplicated and cross-cluster regions were missing. The
  diagram (`esets`, `euler()`, `ClusteredEuler.as_euler_dict(flatten=True)`, `to_euler()`)
  is now always exact. Clustering is opt-in (`use_clustering=True`) and analysis only:
  `clustering`, `metrics`, bridge sets and per-cluster local diagrams.
- A single non-empty set among empty ones got the value of the first (empty) set.

### Changed
- **Much faster for discrete sets** (lists, tuples, sets): regions are computed in one pass
  by grouping elements on the exact keys of the sets containing them, O(total memberships)
  instead of exploring set combinations. 50 sets: 2.3 s → 15 ms; 500 sets: 245 ms.
  Output is unchanged: same regions, value types and element order.
- Continuous sets (intervals, geometries, custom SetLike) are split into connected
  components of the overlap graph, computed independently (in parallel with
  `Euler(..., parallel=True)`) — exact, since components share nothing.
- No redundant deep copies of built-in containers in `adapt_sets` and `Euler`.
- `interval` extra requires `interval-sets>=0.1.3`, restoring the interval integration.
- CI covers Python 3.11, 3.12 and 3.13, each with minimal and all optional
  dependencies, and checks that `uv.lock` is in sync.

## [1.5.0] - 2026-02-06

### Added
- **Spider Logic Extension**: Implementation of Spider Diagrams for formal logical reasoning.
- **Spider Class**: New entity to handle spatial ambiguity, "leg-landing" rationale, and R-sets (complements).
- **Euler.spiders()**: Method to generate the spider-set space ($2^m-1$ cardinality) from an Euler diagram.
- **Generator-based Combinatorics**: Memory-efficient $O(1)$ generation of large combinatorial spaces.
- **New Example**: `case_spider_logic.py` demonstrating formal reasoning and R-set calculation.

## [1.4.0] - 2026-02-01

### Added
- **Universal Adapters**: Eule now supports arbitrary objects via the `SetLike` protocol.
- **Interval Support**: Built-in adapter for `interval-sets` to analyze continuous ranges (timelines, values).
- **Geometry Support**: Built-in adapter for `shapely` to analyze 2D/3D shapes and polygons.
- **3D Box Support**: Adapter for high-dimensional box sets.
- **New Examples**:
  - `case_scatter_hulls.py`: Ecological territory analysis using Convex Hulls.
  - `case_3d_clash_detection.py`: 3D engineering clash detection.
  - `case_scheduling.py`: Team calendar scheduling.
  - `case_nlp_stylometry.py`: Text vocabulary analysis.

### Changed
- Refactored `eule` core to rely on `SetLike` protocol detection.
- Updated documentation to reflect multi-domain capabilities.

## [1.3.0] - Previous
- Initial discrete set support.
