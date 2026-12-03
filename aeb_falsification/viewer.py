"""Build a self-contained 2D viewer from saved final-experiment scenarios.

Run from the repository root: python -m aeb_falsification.viewer
"""
from __future__ import annotations
import argparse
from dataclasses import asdict
import json
import math
from pathlib import Path
from .models import Scenario, SimulationConfig
from .replay import replay
from .search import random_search
from .simulator import simulate

METHODS = ('random', 'robustness_guided', 'diversity_aware', 'archive_cma')
KINDS = ('collision', 'unsafe_separation', 'unsafe_ttc')
TRACE_FIELDS = ('time', 'ego_position', 'ego_speed', 'pedestrian_position',
                'true_distance', 'measured_distance', 'ttc', 'brake_command', 'controller_mode')


def pack_trace(result) -> dict:
    """Encode infinity as null; preserve the actual sampled trajectory values."""
    def clean(value):
        if isinstance(value, str):
            return value
        number = float(value)
        return number if math.isfinite(number) else None
    return {field: [clean(value) for value in getattr(result.trace, field)] for field in TRACE_FIELDS}


def pack_example(identifier, scenario, result, config, *, method, budget, run_seed, origin):
    return {
        'id': identifier, 'scenario': asdict(scenario), 'config': asdict(config),
        'method': method, 'budget': budget, 'run_seed': run_seed, 'origin': origin,
        'outcome': result.failure_type or 'safe',
        'impact_kmh': result.impact_speed * 3.6,
        'min_distance': result.min_distance,
        'violated_properties': list(result.violated_properties),
        'trace': pack_trace(result),
    }


def build_dataset(results_dir: Path) -> dict:
    manifest = json.loads((results_dir / 'manifest.json').read_text())
    examples = []
    # Failure archives contain no safe outcomes. Recover a safe evaluated record
    # from an actual random-testing run in the final experiment configuration.
    first_budget = min(manifest['budgets'])
    first_seed = manifest['seeds'][0]
    config = SimulationConfig(**manifest['simulation'])
    search = random_search(first_budget, first_seed)
    safe = next((r for r in search.records if r.result.failure_type is None), None)
    if safe is None:
        raise ValueError('The selected final random run has no safe comparison scenario')
    examples.append(pack_example('safe', safe.scenario, simulate(safe.scenario, config), config,
        method='random', budget=first_budget, run_seed=first_seed,
        origin=f'Reconstructed safe evaluation {safe.evaluation + 1} from final random-testing run'))
    for budget in manifest['budgets']:
        source = results_dir / 'runs' / f'budget_{budget}' / 'failures.json'
        data = json.loads(source.read_text())
        config = SimulationConfig(**data['simulation'])
        for method in METHODS:
            for kind in KINDS:
                candidates = [f for f in data['failures'] if f['method'] == method and f['outcome']['failure_type'] == kind]
                if not candidates:
                    continue
                saved = min(candidates, key=lambda f: f['outcome']['search_score'])
                result, matches = replay(saved, config)
                if not matches:
                    raise ValueError(f'Saved outcome mismatch: {budget}, {method}, {kind}')
                examples.append(pack_example(f'{budget}-{method}-{kind}', Scenario(**saved['scenario']), result, config,
                    method=method, budget=budget, run_seed=saved['seed'],
                    origin=f'Saved final archive representative: {source.as_posix()}'))
    return {'algorithm_commit': manifest['git']['commit'],
            'description': 'Verified replays of saved experiment scenarios; no physics is simulated in the browser.',
            'examples': examples}


def build_viewer(results_dir: Path, template: Path, output: Path) -> dict:
    data = build_dataset(results_dir)
    encoded = json.dumps(data, allow_nan=False, separators=(',', ':')).replace('<', '\\u003c')
    markup = template.read_text()
    if markup.count('__AEB_DATA__') != 1:
        raise ValueError('Viewer template must contain exactly one data placeholder')
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(markup.replace('__AEB_DATA__', encoded))
    return data


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--results', type=Path, default=Path('experiment_results/final'))
    parser.add_argument('--template', type=Path, default=Path('viewer/template.html'))
    parser.add_argument('--output', type=Path, default=Path('viewer/index.html'))
    args = parser.parse_args()
    data = build_viewer(args.results, args.template, args.output)
    print(f'Built {args.output} with {len(data["examples"])} actual simulation traces')

if __name__ == '__main__':
    main()
