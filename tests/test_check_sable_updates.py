import importlib.util
from pathlib import Path
import tempfile
import io
import json
from unittest import mock
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / 'scripts/check_sable_updates.py'

class ReleaseTests(unittest.TestCase):
    def test_selects_highest_stable_numeric_release_not_nightly_or_alias(self):
        self.assertTrue(SCRIPT.exists(), 'Sable update checker has not been implemented')
        spec = importlib.util.spec_from_file_location('check_sable_updates', SCRIPT)
        assert spec is not None and spec.loader is not None
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        releases = [
            {'tag_name':'v26.9.9','draft':False,'prerelease':False},
            {'tag_name':'v26.12.3','draft':False,'prerelease':False},
            {'tag_name':'v27.0.0','draft':False,'prerelease':True},
            {'tag_name':'v28.0.0','draft':True,'prerelease':False},
            {'tag_name':'latest','draft':False,'prerelease':False},
            {'tag_name':'nightly-29.0.0','draft':False,'prerelease':False},
        ]
        self.assertEqual(module.latest_stable(releases)['tag_name'], 'v26.12.3')

    def test_compares_template_tag_numerically_and_never_rewrites_it(self):
        spec = importlib.util.spec_from_file_location('check_sable_updates', SCRIPT)
        assert spec is not None and spec.loader is not None
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory)/'sable.xml'
            text = '<Container><Repository>git.sable.moe/sableclient/sable-next:26.12.3</Repository></Container>'
            path.write_text(text)
            for version, status in [('v26.12.3','current'),('v26.12.4','update_available'),('v26.9.9','template_ahead')]:
                with self.subTest(version=version):
                    report = module.check_template(path,[{'tag_name':version,'draft':False,'prerelease':False}])
                    self.assertEqual(report['status'],status)
                    self.assertEqual(report['current_version'],'26.12.3')
                    self.assertEqual(path.read_text(),text)

    def test_fetches_every_filtered_page_and_rejects_truncated_or_invalid_api_results(self):
        spec = importlib.util.spec_from_file_location('check_sable_updates', SCRIPT)
        assert spec is not None and spec.loader is not None
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        release = {'tag_name':'v26.12.3','draft':False,'prerelease':False}
        calls = []
        def opener(request, timeout):
            calls.append(request.full_url)
            return io.BytesIO(json.dumps([release,release] if 'page=1&' in request.full_url else [release]).encode())
        self.assertEqual(len(module.fetch_releases(opener=opener,page_size=2,max_pages=3)),3)
        self.assertEqual(len(calls),2)
        self.assertIn('pre-release=false',calls[0])
        with self.assertRaisesRegex(ValueError,'pagination'):
            module.fetch_releases(opener=lambda *a,**k:io.BytesIO(json.dumps([release,release]).encode()),page_size=2,max_pages=1)
        with self.assertRaisesRegex(ValueError,'list'):
            module.fetch_releases(opener=lambda *a,**k:io.BytesIO(b'{"message":"rate limited"}'))

    def test_cli_reports_current_update_and_network_failure_without_mutating_template(self):
        spec = importlib.util.spec_from_file_location('check_sable_updates', SCRIPT)
        assert spec is not None and spec.loader is not None
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        with tempfile.TemporaryDirectory() as directory:
            template = Path(directory)/'sable.xml'
            original = '<Container><Repository>git.sable.moe/sableclient/sable-next:26.12.3</Repository></Container>'
            template.write_text(original)
            output, summary = Path(directory)/'report.json', Path(directory)/'summary.md'
            args = ['--template',str(template),'--output',str(output),'--fail-on-update']
            with mock.patch.dict('os.environ',{'GITHUB_STEP_SUMMARY':str(summary)},clear=True), mock.patch('sys.stdout',new_callable=io.StringIO), mock.patch('sys.stderr',new_callable=io.StringIO):
                for version, code in [('v26.12.3',0),('v26.12.4',10)]:
                    with mock.patch.object(module,'fetch_releases',return_value=[{'tag_name':version,'draft':False,'prerelease':False}]):
                        self.assertEqual(module.main(args),code)
                        self.assertIn(json.loads(output.read_text())['status'],['current','update_available'])
                self.assertIn('26.12.4',summary.read_text())
                output.unlink()
                with mock.patch.object(module,'fetch_releases',side_effect=OSError('offline')):
                    self.assertEqual(module.main(args),1)
                    self.assertFalse(output.exists())
            self.assertEqual(template.read_text(),original)

    def test_rejects_empty_stable_feed_and_invalid_template_versions(self):
        spec = importlib.util.spec_from_file_location('check_sable_updates', SCRIPT)
        assert spec is not None and spec.loader is not None
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        with self.assertRaises(ValueError):
            module.latest_stable([])
        with tempfile.TemporaryDirectory() as directory:
            template=Path(directory)/'sable.xml'
            for image in ['git.sable.moe/sableclient/sable-next:latest','git.sable.moe/sableclient/sable-next:v26.12.3','other/sable:26.12.3','git.sable.moe/sableclient/sable-next@sha256:abc']:
                with self.subTest(image=image):
                    template.write_text('<Container><Repository>'+image+'</Repository></Container>')
                    with self.assertRaises(ValueError):
                        module.check_template(template,[])

if __name__ == '__main__':
    unittest.main()
