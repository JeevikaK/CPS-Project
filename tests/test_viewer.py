"""Data-fidelity checks for the standalone scenario viewer."""
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import numpy as np
from aeb_falsification.viewer import build_dataset, build_viewer, pack_trace
from aeb_falsification import Scenario, simulate


class ViewerTests(unittest.TestCase):
    def test_export_preserves_samples_and_encodes_infinity(self):
        result = simulate(Scenario(8, 60, 2, 1, 0, 0, 1))
        exported = pack_trace(result)
        for field in ('time','ego_position','ego_speed','true_distance','brake_command'):
            np.testing.assert_array_equal(exported[field], getattr(result.trace,field))
        self.assertIn(None, exported['ttc'])
        json.dumps(exported, allow_nan=False)

    def test_final_examples_replay_and_cover_methods_budgets_outcomes(self):
        data=build_dataset(Path('experiment_results/final'))
        self.assertEqual(len(data['examples']), 37)
        self.assertEqual(data['examples'][0]['outcome'],'safe')
        self.assertEqual({e['method'] for e in data['examples']},
                         {'random','robustness_guided','diversity_aware','archive_cma'})
        for budget in (100,300,1000):
            for method in ('random','robustness_guided','diversity_aware','archive_cma'):
                self.assertEqual({e['outcome'] for e in data['examples'] if e['budget']==budget and e['method']==method and e['outcome']!='safe'},
                                 {'collision','unsafe_separation','unsafe_ttc'})
        for e in data['examples']:
            self.assertEqual(len(e['trace']['time']),201)
            self.assertEqual(e['trace']['time'][-1],10)
            self.assertEqual(e['scenario']['seed'],int(e['scenario']['seed']))

    def test_self_contained_export_and_script_safe_data(self):
        with tempfile.TemporaryDirectory() as tmp:
            template=Path(tmp)/'template.html';output=Path(tmp)/'viewer.html'
            template.write_text('<script type="application/json">__AEB_DATA__</script>')
            with patch('aeb_falsification.viewer.build_dataset', return_value={'source':'</script>'}):
                build_viewer(Path('.'),template,output)
            self.assertEqual(output.read_text().count('</script>'),1)
            self.assertIn('\\u003c/script>',output.read_text())
