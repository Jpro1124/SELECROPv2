import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import numpy as np
from PIL import Image
from pyproj import Transformer
from rasterio.features import geometry_mask
from rasterio.transform import from_bounds
from shapely.geometry import mapping
from selecrop import create_app
from selecrop.database.registry import Registry
from selecrop.services.environment_service import Environment
from selecrop.gis import native_cell, checksum
from selecrop.data_import.environment_import import import_environment, safe_path
from selecrop.data_import.criteria_import import import_criteria
from selecrop.services.mock_provider import MockProvider


@unittest.skipUnless(Path('data/rasters').is_dir(), 'Actual environmental kit required')
class EnvironmentalTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp = tempfile.TemporaryDirectory(dir='instance')
        cls.registry = Registry(Path(cls.temp.name) / 'test.sqlite3')
        cls.report = import_environment(cls.registry, 'data/layer_registry.json', activate=True)
        cls.app = create_app({'TESTING': True, 'DATABASE': str(cls.registry.path), 'AUTO_IMPORT': False,
                              'DISPLAY_CACHE': str(Path(cls.temp.name) / 'display')})
        cls.client = cls.app.test_client()
        cls.environment = cls.app.extensions['environment']
        cls.references = json.loads(Path('docs/gis_reference_legacy.json').read_text())['points']
        cls.point = cls.references['worked_ph']['coordinates']

    @classmethod
    def tearDownClass(cls):
        cls.temp.cleanup()

    def post(self, path='/api/assess', **extras):
        return self.client.post(path, json={**self.point, **extras})

    def test_reimport_repairs_relocated_paths_without_changing_release(self):
        relocated = Registry(Path(self.temp.name) / 'relocated.sqlite3')
        with self.registry.connect() as source, relocated.connect() as destination:
            source.backup(destination)
        with relocated.connect() as db:
            db.execute("UPDATE layers SET path='missing-original-location/' || key")
        report = import_environment(relocated, 'data/layer_registry.json')
        self.assertEqual(report['release'], self.registry.active())
        self.assertEqual(relocated.active(), self.registry.active())
        self.assertTrue(all(item['match'] for item in report['hash_checks']))
        for item in relocated.layers():
            self.assertTrue(Path(item['path']).is_file())
            self.assertEqual(checksum(item['path']), item['checksum'])
        self.assertEqual(Environment(relocated).location(self.point)['city_validity'], 'inside')

    def test_reimport_rolls_back_path_repairs_if_existing_metadata_differs(self):
        relocated = Registry(Path(self.temp.name) / 'inconsistent.sqlite3')
        with self.registry.connect() as source, relocated.connect() as destination:
            source.backup(destination)
        with relocated.connect() as db:
            db.execute("UPDATE layers SET path='missing-original-location/' || key")
            db.execute("UPDATE layers SET checksum='inconsistent' WHERE key='rainfall'")
        with self.assertRaisesRegex(ValueError, 'Existing release metadata differs'):
            import_environment(relocated, 'data/layer_registry.json')
        self.assertTrue(all(item['path'].startswith('missing-original-location/') for item in relocated.layers()))

    def test_hashes_metadata_boundary_and_alternative(self):
        self.assertEqual(len(self.report['hash_checks']), 21)
        self.assertTrue(all(item['match'] for item in self.report['hash_checks']))
        self.assertEqual(self.report['boundary']['union_difference_degrees2'], 0)
        self.assertEqual(self.report['alternative_slope']['status'], 'validated')
        boundary = self.client.get('/api/boundary').get_json()
        self.assertEqual(len(boundary['city_boundary']['features']), 1)
        self.assertEqual(len(boundary['barangays']['features']), 26)
        for layer in self.registry.layers():
            self.assertEqual(checksum(layer['path']), layer['checksum'])
        self.assertEqual(self.registry.layer('ph')['metadata']['counts']['missing_inside_city'], 752)
        self.assertEqual(self.registry.layer('slope')['metadata']['unit'], 'percent')
        self.assertEqual(self.registry.layer('ph')['metadata']['scale'], 1)

    def test_verified_reference_and_all_native_containing_cells(self):
        data = self.post('/api/environment').get_json()
        self.assertEqual(data['location']['city_validity'], 'inside')
        self.assertTrue(data['complete'])
        self.assertFalse(data['values_simulated'])
        for factor in data['factors']:
            expected = self.references['worked_ph']['factors'][factor['key']]
            self.assertEqual(factor['version'], expected['checksum'])
            self.assertEqual(factor['cell'], {'row': expected['row'], 'column': expected['column']})
            if factor['code'] is not None:
                self.assertEqual(factor['code'], expected['raw_value'])
            else:
                self.assertAlmostEqual(factor['value'], expected['raw_value'], places=8)
        self.assertAlmostEqual(next(f['value'] for f in data['factors'] if f['key'] == 'ph'), (5*49+10*50+15*51)/300, places=6)
        self.assertEqual(next(f for f in data['factors'] if f['key'] == 'texture')['decoded_label'], 'Sandy clay loam')
        self.assertEqual(next(f for f in data['factors'] if f['key'] == 'drainage')['decoded_label'], 'Moderately well drained')

    def test_outside_coordinate_order_invalid_coordinates_and_edge_policy(self):
        self.assertEqual(self.post(latitude=0, longitude=0).status_code, 422)
        self.assertEqual(self.post(latitude=self.point['longitude'], longitude=self.point['latitude']).status_code, 400)
        for field in ['latitude', 'longitude', 'release_id', 'criteria_version']:
            self.assertEqual(self.post(**{field: {'bad': 'input'}}).status_code, 400)
        city = self.environment.boundaries()['city_boundary'][0]['geometry']
        polygon = list(city.geoms)[0] if city.geom_type == 'MultiPolygon' else city
        longitude, latitude = polygon.exterior.coords[0]
        location = self.environment.location({'longitude': longitude, 'latitude': latitude})
        self.assertTrue(location['on_boundary'])
        self.assertEqual(location['city_validity'], 'inside')

    def test_actual_zero_and_missing_ph_make_all_crops_insufficient(self):
        for key in ('elevation', 'slope'):
            data = self.client.post('/api/environment', json=self.references['zero_' + key]['coordinates']).get_json()
            factor = next(f for f in data['factors'] if f['key'] == key)
            self.assertEqual(factor['value'], 0)
            self.assertTrue(factor['available'])
        data = self.client.post('/api/assess', json=self.references['missing_ph']['coordinates']).get_json()
        self.assertEqual(data['missing_factors'], ['ph'])
        self.assertTrue(all(crop['criteria_status'] == 'insufficient_data' for crop in data['crops']))
        self.assertTrue(all(len(crop['comparisons']) == 7 for crop in data['crops']))
        self.assertFalse(data['recommended_crop_ids'])

    def test_complete_pending_rules_are_not_missing_data_and_mock_is_explicit(self):
        data = self.post(criteria_version=None).get_json()
        self.assertEqual(data['missing_factors'], [])
        self.assertEqual(data['configuration_state'], 'model_configuration_pending')
        self.assertEqual(data['recommendation']['method'], 'trained_model')
        self.assertFalse(data['recommendation']['available'])
        self.assertEqual(data['recommended_crop_ids'], [])
        self.assertTrue(all(crop['criteria_status'] is None for crop in data['crops']))
        self.assertTrue(all(c['state'] == 'model_pending' for crop in data['crops'] for c in crop['comparisons']))
        mock = self.post(provider='mock').get_json()
        self.assertTrue(mock['values_simulated'] and mock['results_simulated'])
        self.assertEqual(mock['provider'], 'mock')
        self.assertEqual(mock['versions']['environment_release'], self.registry.active())
        self.assertEqual(mock['recommended_crop_ids'], ['cacao', 'robusta'])

    def test_db_only_registry_safe_metadata_and_readonly_admin(self):
        with patch('selecrop.import_environment', side_effect=AssertionError('No runtime manifest import')):
            self.assertEqual(self.post('/api/environment').status_code, 200)
        layers = self.client.get('/api/layers').get_json()
        self.assertEqual(len(layers['layers']), 7)
        self.assertNotIn(str(Path.cwd()), json.dumps(layers))
        self.assertNotIn('path', json.dumps(layers))
        self.assertEqual(self.client.get('/api/overlays/not_registered.png').status_code, 404)
        self.assertEqual(self.client.get('/api/layers?release_id=unknown').status_code, 409)
        self.assertEqual(self.client.post('/admin/environment', json={'activate': 'bad'}).status_code, 405)
        with self.assertRaises(ValueError):
            safe_path(Path('data').resolve(), '../app.py')

    def test_unmapped_category_stays_unavailable(self):
        entry = self.registry.layer('texture')
        value, code, reason, _ = native_cell(entry['path'], self.point['longitude'], self.point['latitude'], {**entry['metadata'], 'categories': {}})
        self.assertIsNone(value)
        self.assertEqual(code, 10)
        self.assertEqual(reason, 'unmapped_category')

    def test_unavailable_asset_is_nullable_and_changed_hash_never_falls_back(self):
        ph = self.registry.layer('ph')
        with self.registry.connect() as db:
            db.execute("UPDATE layers SET status='invalid' WHERE release_id=? AND key='ph'", (self.registry.active(),))
        try:
            data = self.post().get_json()
            self.assertEqual(data['missing_factors'], ['ph'])
            self.assertTrue(all(crop['criteria_status'] == 'insufficient_data' for crop in data['crops']))
            layer = next(item for item in self.client.get('/api/layers').get_json()['layers'] if item['key'] == 'ph')
            self.assertFalse(layer['available'])
            self.assertIsNone(layer['image_url'])
        finally:
            with self.registry.connect() as db:
                db.execute("UPDATE layers SET status='validated' WHERE release_id=? AND key='ph'", (self.registry.active(),))
        original_checksum = checksum
        with patch('selecrop.services.environment_service.checksum', side_effect=lambda path: 'changed' if path == ph['path'] else original_checksum(path)):
            response = self.post('/api/environment')
            self.assertEqual(response.status_code, 503)
            self.assertEqual(response.get_json()['error'], 'asset_changed')
            self.assertNotIn('factors', response.get_json())
            self.assertNotIn(ph['path'], response.get_data(as_text=True))

    def test_style_changes_change_cache_identity_without_changing_extraction(self):
        displays = self.app.extensions['displays']
        old = self.registry.layer('rainfall')
        before = self.post('/api/environment').get_json()['factors']
        first_path, first_spec, _ = displays.generate('rainfall')
        changed_meta = {**old['metadata'], 'legend': [dict(item) for item in old['metadata']['legend']]}
        changed_meta['legend'][0]['color'] = '#112233'
        with self.registry.connect() as db:
            db.execute("UPDATE layers SET metadata=? WHERE release_id=? AND key='rainfall'", (json.dumps(changed_meta), self.registry.active()))
        try:
            second_path, second_spec, _ = displays.generate('rainfall')
            self.assertNotEqual(first_spec['style_version'], second_spec['style_version'])
            self.assertNotEqual(first_path, second_path)
            self.assertEqual(before, self.post('/api/environment').get_json()['factors'])
        finally:
            with self.registry.connect() as db:
                db.execute("UPDATE layers SET metadata=? WHERE release_id=? AND key='rainfall'", (json.dumps(old['metadata']), self.registry.active()))

    def test_old_release_survives_new_activation_and_pinned_metadata_is_consistent(self):
        old = self.registry.active()
        candidate = 'engineering-release-copy'
        with self.registry.connect() as db:
            db.execute("INSERT INTO releases(id,status,metadata) SELECT ?,status,metadata FROM releases WHERE id=?", (candidate, old))
            db.execute("INSERT INTO layers SELECT ?,key,path,checksum,status,metadata FROM layers WHERE release_id=?", (candidate, old))
        try:
            self.registry.activate(candidate)
            layers = self.client.get('/api/layers?release_id=' + old).get_json()
            profile = self.post('/api/environment', release_id=old).get_json()
            assessment = self.post(release_id=old, criteria_version=profile['versions']['criteria']).get_json()
            self.assertEqual(layers['release_id'], old)
            self.assertEqual(layers['active_release'], candidate)
            self.assertEqual(profile['versions'], assessment['versions'])
            self.assertEqual(profile['factors'], assessment['factors'])
        finally:
            self.registry.activate(old)

    def test_display_alignment_nodata_alpha_categories_and_raw_invariance(self):
        displays = self.app.extensions['displays']
        before = self.post('/api/environment').get_json()['factors']
        for key in ['ph', 'texture', 'rainfall']:
            path, spec, digest = displays.generate(key)
            image = np.array(Image.open(path))
            projected_city = displays.specification(key)[1]
            inside = geometry_mask([mapping(projected_city)], out_shape=image.shape[:2], transform=from_bounds(*spec['projected_bounds'], spec['width'], spec['height']), invert=True)
            self.assertTrue(np.all(image[~inside, 3] == 0))
            self.assertTrue(np.all(image[inside, 3] > 0))
            inverse = Transformer.from_crs(3857, 4326, always_xy=True)
            left, bottom, right, top = spec['projected_bounds']
            west, south = inverse.transform(left, bottom)
            east, north = inverse.transform(right, top)
            self.assertEqual(spec['bounds'], [[south, west], [north, east]])
            if key == 'ph':
                self.assertTrue(np.any(np.all(image[..., :3] == [160,160,160], axis=-1) & inside))
            if key == 'texture':
                colors = {tuple(displays.color(item['color'])) for item in self.registry.layer(key)['metadata']['legend'] if 'code' in item}
                pixels = {tuple(row) for row in np.unique(image.reshape(-1,4), axis=0) if row[3] == 255}
                self.assertTrue(pixels.issubset(colors))
                self.assertEqual(self.registry.layer(key)['metadata']['present_codes'], [5,9,10])
            served = self.client.get('/api/overlays/' + key + '.png?release_id=' + self.registry.active())
            self.assertEqual(served.status_code, 200)
            self.assertIn(digest, served.headers['ETag'])
            served.close()
        self.assertEqual(before, self.post('/api/environment').get_json()['factors'])

    def test_pinned_criteria_draft_comparisons_and_immutable_versions(self):
        profile = self.post('/api/environment').get_json()
        rules = []
        for crop, *_ in MockProvider.CROPS:
            for factor in profile['factors']:
                rule = {'operator': 'allowed_categories', 'value_kind': 'code', 'values': [factor['code']], 'unit': factor['unit']} if factor['code'] is not None else {'operator':'between', 'minimum': factor['value'], 'maximum':factor['value'], 'include_minimum':True, 'include_maximum':True, 'unit':factor['unit']}
                rules.append({'crop':crop, 'factor':factor['key'], 'rule':rule, 'citation':'Engineered equality test fixture; no agronomic threshold or approval.'})
        filename = Path(self.temp.name) / 'test-criteria.json'
        filename.write_text(json.dumps({'version':'engineering-test-only', 'status':'draft', 'rules':rules}))
        try:
            import_criteria(self.registry, filename, activate=True)
            pinned_absence = self.post(criteria_version=None).get_json()
            self.assertTrue(all(crop['criteria_status'] is None for crop in pinned_absence['crops']))
            data = self.post(criteria_version='engineering-test-only', release_id=profile['versions']['release']).get_json()
            self.assertEqual(data['recommended_crop_ids'], [])
            self.assertEqual(data['configuration_state'], 'model_configuration_pending')
            self.assertTrue(all(crop['criteria_status'] is None for crop in data['crops']))
            self.assertTrue(all(c['state'] == 'model_pending' for crop in data['crops'] for c in crop['comparisons']))
            self.assertEqual(data['versions']['criteria'], 'engineering-test-only')
            self.assertFalse(data['results_simulated'])
            self.assertTrue(all(not crop['model']['available'] for crop in data['crops']))
            rules[0]['rule']['unit'] = 'wrong'
            filename.write_text(json.dumps({'version':'engineering-test-only', 'status':'draft', 'rules':rules}))
            with self.assertRaises(ValueError):
                import_criteria(self.registry, filename, activate=True)
        finally:
            with self.registry.connect() as db:
                db.execute("DELETE FROM settings WHERE name='criteria_version'")


if __name__ == '__main__':
    unittest.main()
