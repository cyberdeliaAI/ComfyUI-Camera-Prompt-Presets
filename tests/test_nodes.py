"""Isolated tests using dummy ComfyUI modules, no actual ComfyUI needed."""
import asyncio
import importlib.util
import json
import sys
import tempfile
import types
import unittest
from collections import Counter
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[1]
CONTEMPORARY_LIBRARIES = (
    "beauty_photography.json",
    "fashion_editorial.json",
    "glamour_photography.json",
    "lifestyle_photography.json",
    "modern_camera_looks.json",
    "natural_portraits.json",
    "social_media_photography.json",
    "studio_lighting.json",
)

class DummyRoutes:
    def get(self, path):
        return lambda fn: fn
    def post(self, path):
        return lambda fn: fn

class TestCameraPromptPresets(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temporary = tempfile.TemporaryDirectory()
        fake_folder = types.ModuleType("folder_paths")
        fake_folder.get_input_directory = lambda: cls.temporary.name
        fake_server = types.ModuleType("server")
        fake_server.PromptServer = type('PromptServer', (), {'instance':types.SimpleNamespace(routes=DummyRoutes())})
        sys.modules['folder_paths'] = fake_folder
        sys.modules['server'] = fake_server
        spec=importlib.util.spec_from_file_location('camera_prompt_test_nodes', PROJECT / 'nodes.py')
        cls.module=importlib.util.module_from_spec(spec)
        spec.loader.exec_module(cls.module)

    @classmethod
    def tearDownClass(cls):
        cls.temporary.cleanup()

    def test_none_keeps_base_prompt(self):
        node=self.module.CameraPromptPresets()
        none=self.module.NO_PRESET
        self.assertEqual(node.compose('A portrait.', 'built_in:default.json', none),
                         ('A portrait.', '', none))
        self.assertIs(node.VALIDATE_INPUTS('uploaded:missing.json', none), True)
        self.assertEqual(node.IS_CHANGED('A portrait.', 'uploaded:missing.json', none),
                         'camera-prompt-disabled')
        self.assertIn(none, node.INPUT_TYPES()['required']['preset'][0])
        self.assertEqual(node.INPUT_TYPES()['required']['preset'][1]['default'],
                         'Mobile Phone | Medium (2005)')

    def test_missing_presets_still_fail(self):
        self.assertIsInstance(self.module.CameraPromptPresets.VALIDATE_INPUTS(
            'uploaded:missing.json', 'Previously selected preset'), str)
        with self.assertRaises(ValueError):
            self.module.CameraPromptPresets().compose(
                'A portrait.', 'built_in:default.json', 'Previously selected preset')

    def test_all_json_libraries_are_valid(self):
        libraries = sorted((PROJECT / "libraries").glob("*.json"))
        self.assertEqual(len(libraries), 16)
        for path in libraries:
            with self.subTest(library=path.name):
                data = self.module._read_and_validate(path.read_bytes())
                self.assertGreater(len(data), 0)
                self.assertEqual(len({p["title"].casefold() for p in data}), len(data))
                self.assertNotIn(self.module.NO_PRESET, {p["title"] for p in data})

    def test_contemporary_libraries_are_selectable_and_compose(self):
        node = self.module.CameraPromptPresets()
        choices = node.INPUT_TYPES()["required"]["library"][0]
        base = "An everyday scene with a person sitting by a table."

        for filename in CONTEMPORARY_LIBRARIES:
            library = f"built_in:{filename}"
            with self.subTest(library=library):
                self.assertIn(library, choices)
                path = PROJECT / "libraries" / filename
                raw = json.loads(path.read_text(encoding="utf-8"))
                self.assertEqual(set(raw), {"name", "version", "description", "presets"})
                for field in ("name", "version", "description"):
                    self.assertIsInstance(raw[field], str)
                    self.assertTrue(raw[field].strip())
                presets = self.module._load_presets(library)
                self.assertEqual(presets, raw["presets"])

                request = types.SimpleNamespace(query={"library": library})
                response = asyncio.run(self.module.list_presets(request))
                self.assertEqual(response.status, 200)
                self.assertEqual(json.loads(response.body)["presets"], [
                    {"title": preset["title"], "category": preset["category"]}
                    for preset in presets
                ])

                for preset in presets:
                    title, suffix = preset["title"], preset["prompt"]
                    with self.subTest(preset=title):
                        self.assertIs(node.VALIDATE_INPUTS(library, title), True)
                        self.assertEqual(node.compose(base, library, title), (
                            f"{base}\n\n{suffix}", suffix, title,
                        ))

    def test_contemporary_presets_are_unique_across_bundled_libraries(self):
        bundled = {
            path.name: self.module._load_presets(f"built_in:{path.name}")
            for path in (PROJECT / "libraries").glob("*.json")
        }

        def normalized(value):
            return " ".join(value.split()).casefold()

        for field in ("title", "prompt"):
            counts = Counter(
                normalized(preset[field])
                for presets in bundled.values()
                for preset in presets
            )
            for filename in CONTEMPORARY_LIBRARIES:
                for preset in bundled[filename]:
                    with self.subTest(library=filename, preset=preset["title"], field=field):
                        self.assertEqual(counts[normalized(preset[field])], 1)

    def test_example_json_libraries_are_valid(self):
        examples = sorted((PROJECT / "examples").glob("*.json"))
        self.assertGreaterEqual(len(examples), 2)
        for path in examples:
            with self.subTest(example=path.name):
                data = self.module._read_and_validate(path.read_bytes())
                self.assertGreater(len(data), 0)

    def test_all_included(self):
        presets=self.module._load_presets('built_in:early_mobile_phone.json')
        self.assertEqual(len(presets), 34)
        self.assertEqual(len({p['title'] for p in presets}), 34)
        self.assertTrue(all(p['prompt'] for p in presets))

    def test_append_and_outputs(self):
        node=self.module.CameraPromptPresets()
        result=node.compose('A young dog running outdoors.', 'built_in:early_mobile_phone.json', 'Quick | Medium')
        self.assertTrue(result[0].startswith('A young dog running outdoors.\n\n'))
        self.assertEqual(result[1], next(p['prompt'] for p in self.module._load_presets('built_in:early_mobile_phone.json') if p['title'] == 'Quick | Medium'))
        self.assertEqual(result[2], 'Quick | Medium')

    def test_empty_base(self):
        node=self.module.CameraPromptPresets()
        final, suffix, _=node.compose('', 'built_in:early_mobile_phone.json', 'Quick | Mild')
        self.assertEqual(final, suffix)

    def test_validate_dynamic_selection(self):
        node=self.module.CameraPromptPresets
        self.assertIs(node.VALIDATE_INPUTS('built_in:early_mobile_phone.json','Quick | Medium'), True)
        self.assertIsInstance(node.VALIDATE_INPUTS('built_in:early_mobile_phone.json','Does not exist'), str)

    def test_invalid_json(self):
        for bad in (b'{', b'[]', b'{"presets":[]}', b'{"presets":[{"title":"x"}]}'):
            with self.assertRaises(ValueError): self.module._read_and_validate(bad)

    def test_duplicate_names(self):
        payload={'presets':[{'title':'Foo','prompt':'One'},{'title':'foo','prompt':'Two'}]}
        with self.assertRaisesRegex(ValueError,'Duplicate'):
            self.module._read_and_validate(json.dumps(payload).encode())

    def test_no_path_traversal(self):
        with self.assertRaises(ValueError):
            self.module._resolve_library('uploaded:../../passwd.json')

    def test_hash_changes_with_uploaded_file(self):
        folder=self.module.UPLOAD_FOLDER
        folder.mkdir(parents=True, exist_ok=True)
        path=folder / 'test.json'
        path.write_text(json.dumps({'presets':[{'title':'One','prompt':'X'}]}),'utf-8')
        node=self.module.CameraPromptPresets
        old=node.IS_CHANGED('base','uploaded:test.json','One')
        path.write_text(json.dumps({'presets':[{'title':'One','prompt':'Y'}]}),'utf-8')
        new=node.IS_CHANGED('base','uploaded:test.json','One')
        self.assertNotEqual(old,new)

    def test_list_endpoint(self):
        class R:
            query={'library':'built_in:early_mobile_phone.json'}
        response=asyncio.run(self.module.list_presets(R()))
        self.assertEqual(response.status,200)
        self.assertEqual(len(json.loads(response.body)['presets']),34)

if __name__ == '__main__': unittest.main()
