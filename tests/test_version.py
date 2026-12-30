"""Check release naming in a source-only checkout, without Blender or the ZIP."""
import json
from pathlib import Path
import sys
import unittest

REPO = Path(__file__).resolve().parents[1]
SCRIPTS, = REPO.glob('HNBEMC-*/scripts')
sys.path.insert(0, str(SCRIPTS))
import package_release
from project_version import BLENDS, NAME, SCENE_NAME, VERSION


class VersionTests(unittest.TestCase):
    def test_release_paths(self):
        self.assertEqual(NAME, f'HNBEMC-{VERSION}')
        self.assertEqual(SCRIPTS.parent.name, NAME)
        self.assertEqual(BLENDS[-1], f'{NAME}.blend')
        self.assertTrue(SCENE_NAME.endswith(' ' + VERSION))
        self.assertEqual(package_release.ZIP, REPO / 'dist' / f'{NAME}.zip')
        self.assertEqual(package_release.CHECKSUM, REPO / 'dist' / f'{NAME}.zip.sha256')

    def test_atlas_matches_project_and_baseline(self):
        root = SCRIPTS.parent
        script = (root / 'assets/atlas-data.js').read_text('utf8')
        atlas = json.loads(script.strip().removeprefix('window.CAMPUS=').removesuffix(';'))
        self.assertEqual(atlas['version'], VERSION)
        self.assertEqual(atlas['model'], 'blender/' + BLENDS[-1])
        poses = json.loads((root / 'data/baseline_poses.json').read_text('utf8'))
        self.assertEqual({p['id'] for p in atlas['photos'] if p['prior']}, set(poses))
        for photo in atlas['photos']:
            if photo['prior']:
                self.assertEqual(photo['prior'], f"assets/baseline/REF_{photo['id']}.png")

    def test_repository_links(self):
        readme = (REPO / '.github/README.md').read_text('utf8')
        self.assertIn(f'../{NAME}/scripts/project_version.py', readme)
        self.assertIn(f'blender/{BLENDS[-1]}', readme)
        self.assertNotRegex(readme, r'\bV[1-3]\b|_V[1-3]')


if __name__ == '__main__':
    unittest.main()
