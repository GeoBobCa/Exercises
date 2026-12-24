"""Check preview regeneration without launching a server or using timed sleeps."""
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import Mock, patch
from exercise_site.watch import watch_data


class WatchTests(TestCase):
    """Check that YAML edits request a new generation pass."""

    def test_edit_triggers_generation(self):
        """Simulate one input edit followed by the stop signal."""
        with TemporaryDirectory() as directory:
            root = Path(directory)
            (root / 'data').mkdir()
            data = root / 'data/exercises.yaml'
            data.write_text('exercises: []')
            stop = Mock()
            def next_wait(interval):
                """Modify one file during the first loop, then stop the second loop."""
                if stop.wait.call_count == 1:
                    data.write_text('exercises: []\n# changed')
                    return False
                return True
            stop.wait.side_effect = next_wait
            with patch('exercise_site.watch.generate') as generate:
                watch_data(root, stop)
                generate.assert_called_once_with(root)
