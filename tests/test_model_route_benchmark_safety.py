"""Evidence-only route benchmarks must preserve their own input authority."""
import json
import os
import hashlib

import pytest

from scripts import benchmark_model_routes as cli


@pytest.mark.parametrize('change', ['replace', 'remove'])
def test_benchmark_identity_binds_policy_image_used_for_scoring(tmp_path, monkeypatch, change):
    policy = tmp_path / 'models/benchmark-policy.json'
    policy.parent.mkdir()
    image = json.dumps({'model_routing': {
        'route_stability': {'max_jensen_shannon_bits_before_review': 0.2,
                            'minimum_top1_agreement_before_review': 0.8,
                            'minimum_top3_overlap_before_review': 0.9},
        'domain_floors': {'required': True},
        'complexity_tax': {'materiality_source': 'registered_benchmark_manifest'},
    }}).encode()
    policy.write_bytes(image)

    def score(*args, **kwargs):
        assert kwargs['max_js_bits'] == 0.2
        assert kwargs['min_top1_agreement'] == 0.8
        assert kwargs['min_top3_overlap'] == 0.9
        if change == 'remove':
            policy.unlink()
        else:
            policy.write_bytes(b'{"different_policy":true}')
        return {'authority_granted': False}

    monkeypatch.setattr(cli, 'benchmark_route_outcomes', score)
    result = cli.benchmark_payload(tmp_path, {
        'schema_version': 'px.model-route-benchmark-input/1.0',
        'fixture_sha256': 'a' * 64, 'domain_floors': {'coding': 0.5},
        'materiality': {}, 'incumbent': [], 'candidate': [],
    })
    assert result['benchmark_policy_sha256'] == hashlib.sha256(image).hexdigest()
    assert result['authority_granted'] is False
    assert result['auto_promotion_allowed'] is False
    body = {key: value for key, value in result.items() if key != 'envelope_sha256'}
    assert result['envelope_sha256'] == cli.content_sha256(body)


@pytest.mark.parametrize('alias', ['input', 'policy', 'input_hardlink', 'policy_hardlink'])
def test_benchmark_report_refuses_input_and_policy_aliases(tmp_path, monkeypatch, alias):
    root = tmp_path / 'project'
    policy = root / 'models/benchmark-policy.json'
    policy.parent.mkdir(parents=True)
    policy.write_text('{"retained_policy":true}\n')
    source = tmp_path / 'benchmark-input.json'
    source.write_text('{"retained_fixture":true}\n')
    protected = source if alias.startswith('input') else policy
    output = protected
    if alias.endswith('hardlink'):
        output = tmp_path / 'report-alias.json'
        os.link(protected, output)
    before = {path: path.read_bytes() for path in {source, policy, output}}
    calls = []
    monkeypatch.setattr(cli, 'benchmark_payload', lambda *args: calls.append(args) or {'authority_granted': False})
    monkeypatch.setattr('sys.argv', ['benchmark', '--root', str(root), '--input', str(source), '--output', str(output)])
    with pytest.raises(ValueError):
        cli.main()
    assert not calls
    assert {path: path.read_bytes() for path in before} == before


def test_benchmark_report_uses_a_separate_output(tmp_path, monkeypatch):
    root = tmp_path / 'project'
    policy = root / 'models/benchmark-policy.json'
    policy.parent.mkdir(parents=True)
    policy.write_text('{"retained_policy":true}\n')
    source = tmp_path / 'input.json'
    source.write_text('{}\n')
    output = tmp_path / 'reports/result.json'
    before = {path: path.read_bytes() for path in (source, policy)}
    monkeypatch.setattr(cli, 'benchmark_payload', lambda *args: {'authority_granted': False})
    monkeypatch.setattr('sys.argv', ['benchmark', '--root', str(root), '--input', str(source), '--output', str(output)])
    assert cli.main() == 0
    assert json.loads(output.read_text())['authority_granted'] is False
    assert {path: path.read_bytes() for path in before} == before


@pytest.mark.parametrize('suffix', ['.', ' '])
def test_benchmark_publication_refuses_windows_normalized_path_aliases(tmp_path, suffix):
    target = tmp_path / ('result.json' + suffix)
    retained = tmp_path / 'result.json'
    retained.write_bytes(b'{"previous":true}\n')
    with pytest.raises(ValueError):
        cli._atomic_write(target, '{"replacement":true}\n')
    assert retained.read_bytes() == b'{"previous":true}\n'


@pytest.mark.parametrize('suffix', ['.', ' '])
def test_benchmark_publication_refuses_normalized_parent_aliases(tmp_path, suffix):
    retained = tmp_path / 'reports'
    retained.mkdir()
    report = retained / 'result.json'
    report.write_bytes(b'{"previous":true}\n')
    with pytest.raises(ValueError):
        cli._atomic_write(tmp_path / ('reports' + suffix) / 'result.json', '{"replacement":true}\n')
    assert report.read_bytes() == b'{"previous":true}\n'
