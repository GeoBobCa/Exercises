"""Exercise data validation, rendering, and safe regeneration as one workflow."""
import json
from pathlib import Path
import shutil
import tempfile
import unittest
import yaml
from exercise_site.catalog import load_catalog
from exercise_site.generate import generate
from exercise_site.render import url_between

ROOT = Path(__file__).resolve().parent.parent


class CatalogTests(unittest.TestCase):
    """Check real starter data and representative editing mistakes."""

    def setUp(self):
        """Copy only input data into an isolated scratch project."""
        self.scratch = tempfile.TemporaryDirectory()
        self.addCleanup(self.scratch.cleanup)
        self.root = Path(self.scratch.name)
        shutil.copytree(ROOT / 'data', self.root / 'data')

    def mutate(self, kind, edit):
        """Apply a test change to a copied YAML collection."""
        path = self.root / 'data' / f'{kind}.yaml'
        document = yaml.safe_load(path.read_text())
        edit(document[kind])
        path.write_text(yaml.safe_dump(document, sort_keys=False), encoding='utf-8')

    def test_real_data_and_json_export(self):
        """Generate the promised starter content and a reusable normalized export."""
        catalog = generate(self.root)
        self.assertEqual(len(catalog['exercises']), 10)
        self.assertEqual(len(catalog['routines']), 3)
        self.assertEqual(len(catalog['playlists']), 3)
        export = json.loads((self.root / 'docs/assets/catalog.json').read_text())
        self.assertEqual(export['schema_version'], 1)
        self.assertIn('watch_url', export['exercises'][0]['video'])
        self.assertIn('data-video-src', (self.root / 'docs/generated/exercises/seated-movement-sample.md').read_text())

    def test_duplicate_yaml_keys(self):
        """Report duplicated keys rather than keeping the last one silently."""
        path = self.root / 'data/exercises.yaml'
        path.write_text('exercises: []\nexercises: []\n')
        with self.assertRaisesRegex(ValueError, 'Duplicate YAML key'):
            load_catalog(self.root / 'data')

    def test_duplicate_and_invalid_ids(self):
        """Prevent overwriting a page or escaping its generated directory."""
        self.mutate('exercises', lambda items: items.append(dict(items[0])))
        with self.assertRaisesRegex(ValueError, 'Duplicate id'):
            generate(self.root)
        self.mutate('exercises', lambda items: items.pop())
        self.mutate('exercises', lambda items: items[0].update(id='../escape'))
        with self.assertRaisesRegex(ValueError, 'Invalid id'):
            generate(self.root)

    def test_unknown_reference_does_not_change_existing_output(self):
        """Validation failure must happen before generated pages are replaced."""
        generate(self.root)
        before = (self.root / 'docs/index.md').read_bytes()
        self.mutate('routines', lambda items: items[0]['exercises'].append('missing-exercise'))
        with self.assertRaisesRegex(ValueError, 'unknown exercises'):
            generate(self.root)
        self.assertEqual(before, (self.root / 'docs/index.md').read_bytes())

    def test_unknown_fields_and_wrong_types(self):
        """Catch common misspellings and accidental scalar instructions."""
        self.mutate('exercises', lambda items: items[0].update(instructions='Not a list'))
        with self.assertRaisesRegex(ValueError, 'instructions'):
            load_catalog(self.root / 'data')
        self.mutate('exercises', lambda items: items[0].update(instructions=[], favourit=True))
        with self.assertRaisesRegex(ValueError, 'Unknown fields'):
            load_catalog(self.root / 'data')

    def test_rendered_text_is_escaped(self):
        """Exercise content must remain plain text even when it contains HTML."""
        self.mutate('exercises', lambda items: items[0].update(title='<script>alert(1)</script>'))
        generate(self.root)
        content = (self.root / 'docs/index.md').read_text()
        self.assertNotIn('<script>', content)
        self.assertIn('&lt;script&gt;', content)

    def test_stale_pages_removed_manual_notes_kept(self):
        """Removing a routine removes its generated page but keeps authored notes."""
        generate(self.root)
        note = self.root / 'docs/generated/my-note.md'
        note.write_text('# My handwritten note')
        self.mutate('routines', lambda items: items.pop())
        generate(self.root)
        self.assertFalse((self.root / 'docs/generated/routines/balance-and-footwork.md').exists())
        self.assertEqual(note.read_text(), '# My handwritten note')

    def test_manual_page_conflict(self):
        """Refuse to replace an existing page that lacks the generator marker."""
        (self.root / 'docs').mkdir()
        (self.root / 'docs/index.md').write_text('# My existing homepage')
        with self.assertRaisesRegex(ValueError, 'manually edited'):
            generate(self.root)

    def test_manifest_cannot_delete_outside_generated_area(self):
        """A bad manifest must not grant access to other project files."""
        generate(self.root)
        (self.root / 'docs/assets/generated-files.json').write_text('["../README.md"]')
        with self.assertRaisesRegex(ValueError, 'Unsafe'):
            generate(self.root)

    def test_check_does_not_write_pages(self):
        """Validation mode leaves output untouched."""
        generate(self.root, check_only=True)
        self.assertFalse((self.root / 'docs').exists())

    def test_relative_links_support_repository_subpaths(self):
        """Use relative paths so a GitHub project site works below its repo prefix."""
        self.assertEqual(url_between('index.md', 'generated/exercises/index.md'), 'generated/exercises/index.md')
        self.assertEqual(url_between('generated/routines/gym-session.md', 'generated/exercises/my-warm-up.md'), '../exercises/my-warm-up.md')
