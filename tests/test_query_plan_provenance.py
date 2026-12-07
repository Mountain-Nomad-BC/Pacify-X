from dataclasses import replace

import pytest

from runtime.query_planner import LexiconEntry, QueryPlanner, _sha
from runtime.retrieval import RetrievalSource, retrieve


def reseal(plan, **changes):
    plan = replace(plan, **changes)
    return replace(plan, plan_sha256=_sha({
        'normalized_query': plan.normalized_query,
        'exact_identifiers': sorted(plan.exact_identifiers),
        'exact_keys': sorted(plan.exact_keys),
        'aliases_resolved': [list(x) for x in sorted(plan.aliases_resolved)],
        'expansions': sorted(plan.expansions),
        'facets': {k: sorted(v) for k, v in sorted(plan.facets.items())},
        'direct_blockers': sorted(plan.direct_blockers),
        'lexicon_sha256': plan.lexicon_sha256,
    }))


@pytest.mark.parametrize('changes', [
    {'exact_identifiers': ('unrelated',)},
    {'expansions': ('secret unrelated',)},
    {'normalized_query': 'unrelated'},
    {'lexicon_sha256': '0' * 64},
    {'raw_query': 'source_id:unrelated'},
    {'authority_granted': 0},
])
def test_resealed_forgery_refused_before_source_scoring(changes):
    plan = reseal(QueryPlanner().plan('weather'), **changes)
    source = RetrievalSource('unrelated', 'Unrelated', 'secret', ('public',), 'fixture', dense_score=float('nan'))
    with pytest.raises(ValueError, match='query plan'):
        retrieve('weather', (source,), identity_scope=(), query_plan=plan)


def test_plan_from_different_query_refused():
    with pytest.raises(ValueError, match='query plan'):
        retrieve('weather', (), identity_scope=(), query_plan=QueryPlanner().plan('source_id:unrelated'))


def test_custom_lexicon_requires_configured_planner_and_preserves_visibility():
    planner = QueryPlanner((LexiconEntry('rain', ('precipitation',)),))
    plan = planner.plan('precipitation source_id:private')
    with pytest.raises(ValueError, match='query plan'):
        retrieve(plan.raw_query, (), identity_scope=(), query_plan=plan)
    sources = (
        RetrievalSource('private', 'Hidden', 'rain', ('owner',), 'fixture'),
        RetrievalSource('public', 'Rain', 'rain', ('public',), 'fixture'),
    )
    result = retrieve(plan.raw_query, sources, identity_scope=(), query_plan=plan, query_planner=planner)
    assert [h.source_id for h in result.hits] == ['public']
    assert result.filtered_source_ids == ('private',)
    assert result.query_plan_sha256 == plan.plan_sha256


def test_changed_lexicon_and_mutable_facets_refused():
    old = QueryPlanner((LexiconEntry('rain', ('precipitation',)),))
    new = QueryPlanner((LexiconEntry('snow', ('precipitation',)),))
    plan = old.plan('precipitation')
    with pytest.raises(ValueError, match='query plan'):
        retrieve(plan.raw_query, (), identity_scope=(), query_plan=plan, query_planner=new)
    plan.facets['terminology'] = ('forged',)
    with pytest.raises(ValueError, match='query plan'):
        retrieve(plan.raw_query, (), identity_scope=(), query_plan=reseal(plan), query_planner=old)


def test_recreated_planner_and_concurrent_valid_plans():
    from concurrent.futures import ThreadPoolExecutor

    entries = (LexiconEntry('rain', ('precipitation',)),)
    original = QueryPlanner(entries)
    restarted = QueryPlanner(entries)
    source = RetrievalSource('exact', 'Other', 'unrelated', ('public',), 'fixture')

    def check(index):
        plan = original.plan(f'precipitation source_id:exact {index}')
        result = retrieve(plan.raw_query, (source,), identity_scope=(), query_plan=plan, query_planner=restarted)
        assert result.hits[0].exact_identifier is True
        return result.query_plan_sha256

    with ThreadPoolExecutor(max_workers=4) as pool:
        assert len(set(pool.map(check, range(16)))) == 16
