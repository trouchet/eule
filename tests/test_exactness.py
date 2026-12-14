"""Exactness of the Euler diagram, with and without clustering.

Every region must hold exactly the elements contained in all of its sets and in
none of the others. Compared against a direct reference on random inputs,
including more than 30 sets (where clustering used to be enabled automatically).
"""
import random
from collections import defaultdict

import pytest

from eule import Euler, euler
from eule.clustering import ClusteredEuler
from eule.core import (
    _connected_components,
    _may_intersect,
    euler_func,
    euler_generator,
)


def reference(sets):
    """Exact regions: group elements by the sorted keys of the sets containing them."""
    if isinstance(sets, list):
        sets = dict(enumerate(sets))
    keys_of = defaultdict(list)
    for key in sorted(sets):
        for element in set(sets[key]):
            keys_of[element].append(key)
    regions = defaultdict(set)
    for element, keys in keys_of.items():
        regions[tuple(keys)].add(element)
    return dict(regions)


def as_sets(diagram):
    return {key: set(value) for key, value in diagram.items()}


def random_sets(rng, n_sets, universe, p):
    return {
        f'S{i:02d}': [e for e in range(universe) if rng.random() < p]
        for i in range(n_sets)
    }


@pytest.mark.parametrize('seed', range(40))
def test_euler_is_exact_on_random_sets(seed):
    rng = random.Random(seed)
    sets = random_sets(rng, rng.randint(1, 12), rng.randint(1, 40), rng.random())
    assert as_sets(euler(sets)) == reference(sets)


@pytest.mark.parametrize('seed', range(3))
@pytest.mark.parametrize('options', [
    {},
    {'use_clustering': True, 'method': 'leiden'},
    {'use_clustering': True, 'method': 'hierarchical'},
    {'use_clustering': True, 'allow_overlap': True},
])
def test_many_sets_are_exact_with_or_without_clustering(seed, options):
    """More than 30 sets: clustering is analysis only and never changes the diagram"""
    rng = random.Random(seed)
    sets = random_sets(rng, 35, 120, 0.05)
    e = Euler(sets, **options)
    assert as_sets(e.esets) == reference(sets)
    assert e.use_clustering == bool(options.get('use_clustering'))


@pytest.mark.parametrize('method', ['leiden', 'hierarchical'])
def test_clustered_euler_flatten_is_exact(method):
    rng = random.Random(11)
    sets = random_sets(rng, 32, 100, 0.06)
    ce = ClusteredEuler(sets, method=method, use_parallel=False)
    assert as_sets(ce.as_euler_dict(flatten=True)) == reference(sets)
    assert as_sets(ce.to_euler().esets) == reference(sets)
    # Local diagrams stay available, keyed by (cluster_id, region keys)
    assert all(isinstance(key[1], tuple) for key in ce.as_euler_dict(flatten=False))


def test_bridge_element_lands_in_cross_cluster_region():
    """An element shared by sets of different clusters belongs to their joint region"""
    sets = {f'A{i}': list(range(10 * i, 10 * i + 8)) for i in range(20)}
    sets['A0'].append(195)  # also in A19
    diagram = Euler(sets, use_clustering=True).esets
    assert diagram[('A0', 'A19')] == [195]
    assert 195 not in diagram[('A19',)]


def test_single_non_empty_set_among_empty_ones():
    """Regression: the lone non-empty set used to get the first (empty) set's value"""
    sets = {'k91': [], 'k85': [], 'k40': [0]}
    assert euler_func(sets) == {('k40',): [0]}
    assert list(euler_generator(sets)) == [(('k40',), [0])]


def test_value_type_and_order_follow_last_set_in_input_order():
    """Compatible with the recursive algorithm's output, not only set-equal"""
    assert euler_func({'a': [3, 1, 2, 9], 'b': [9, 2, 7, 3]}) == \
        {('a', 'b'): [9, 2, 3], ('a',): [1], ('b',): [7]}
    mixed = euler_func({'a': [1, 2, 3], 'b': {2, 3, 4}})
    assert mixed == {('a', 'b'): {2, 3}, ('a',): [1], ('b',): {4}}
    mixed = euler_func({'b': {2, 3, 4}, 'a': [1, 2, 3]})
    assert type(mixed[('a', 'b')]) is list


def test_list_input_and_empty_sets():
    assert euler_func([[1, 2], [2, 3], []]) == {(0, 1): [2], (0,): [1], (1,): [3]}
    assert euler_func({'a': [], 'b': []}) == {}


class Bag:
    """Minimal non-discrete SetLike: forces the connected-components path"""

    def __init__(self, elements=()):
        self.elements = frozenset(elements)

    def union(self, other):
        return Bag(self.elements | other.elements)

    def intersection(self, other):
        return Bag(self.elements & other.elements)

    def difference(self, other):
        return Bag(self.elements - other.elements)

    def __bool__(self):
        return bool(self.elements)

    def __iter__(self):
        return iter(self.elements)

    def __len__(self):
        return len(self.elements)


@pytest.mark.parametrize('parallel', [False, True])
def test_setlike_components_are_exact(parallel):
    rng = random.Random(5)
    raw = {}
    for block in range(3):  # three disconnected groups of sets
        for i in range(4):
            raw[f'B{block}_{i}'] = {100 * block + e for e in range(12) if rng.random() < 0.4} or {100 * block}
    bags = {key: Bag(value) for key, value in raw.items()}
    assert len(_connected_components(bags)) >= 3
    e = Euler(bags, parallel=parallel)
    assert {key: set(value) for key, value in e.esets.items()} == reference(raw)


class Opaque:
    def intersection(self, other):
        raise TypeError('unsupported')


def test_may_intersect_assumes_overlap_when_undecidable():
    assert _may_intersect(Opaque(), Opaque()) is True
    assert _may_intersect(Bag({1}), Bag({2})) is False
    assert _may_intersect(Bag({1}), Bag({1, 2})) is True


def test_interval_sets_mixed_with_list():
    interval_sets = pytest.importorskip('interval_sets')
    from eule.adapters.interval_sets import register_interval_sets
    register_interval_sets()
    mixed = {
        'intervals': interval_sets.IntervalSet([interval_sets.Interval(0, 10)]),
        'points': [1, 2, 3],
    }
    assert set(euler(mixed)) >= {('intervals',)}


def test_input_is_not_mutated_and_snapshot_is_independent():
    data = {'a': [1, 2, 3], 'b': {2, 3, 4}}
    e = Euler(data)
    assert data == {'a': [1, 2, 3], 'b': {2, 3, 4}}
    data['a'].append(99)
    data['b'].add(99)
    assert e.sets == {'a': [1, 2, 3], 'b': {2, 3, 4}}
    region = e.esets[('a', 'b')]
    region.add(42) if isinstance(region, set) else region.append(42)
    assert euler({'a': [1, 2, 3], 'b': {2, 3, 4}})[('a', 'b')] == {2, 3}
