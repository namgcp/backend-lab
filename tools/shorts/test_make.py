"""Fast regression checks: no model loading, network, or video encoding."""
import copy
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from types import SimpleNamespace
import numpy as np
import make
import draw


class StoryTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.story = dict(title='Demo', brand='DEMO', strapline='/ VÍ DỤ', episode='01', scenes=[dict(
            id='flow', type='flow', label='LUỒNG', title=['Dữ liệu đi đâu?'], tag='MINH HỌA',
            beats=[dict(text='Một câu ngắn.'), dict(text='Một câu nữa.')],
            visual=dict(mode='send', nodes=[dict(label=x, sub='Chương trình') for x in ['A','B','C']], steps=['GỬI','LƯU','ĐỌC'],focus=[0,1]))])

    def load(self):
        (self.root/'story.json').write_text(json.dumps(self.story))
        return make.load_story(self.root)

    def test_default_native_speed_and_preview(self):
        story, _ = self.load()
        self.assertEqual(story['voice']['speed'], 1.0)
        timeline = make.draft_timeline(story)
        for t in [0, .5, 1.99, 2, 3.9]:
            self.assertEqual(draw.frame(story, timeline['scenes'][0], 0, t, timeline).size, (1080,1920))
        self.assertIn('00:00:00,000 --> 00:00:02,000', make.subtitle_text(timeline))

    def test_cache_tracks_content_and_voice_not_scene(self):
        voice = make.VOICE.copy()
        a = make.voice_key('A', voice)
        self.assertEqual(a, make.voice_key('A', voice))
        self.assertNotEqual(a, make.voice_key('B', voice))
        for key, value in [('speed', 1.1), ('preset', 'Other'), ('pause', .2), ('seed', 123)]:
            self.assertNotEqual(a, make.voice_key('A', voice | {key:value}))

    def test_native_speed_bypasses_tempo_and_cache_survives_reorder(self):
        story, _ = self.load()
        story['checks']['duration'] = [1, 90]
        out = self.root/'artifacts'
        out.mkdir()
        calls = []
        class FakeVoice:
            sample_rate = 48000
            def __init__(self, **kwargs):
                pass
            def list_preset_voices(self):
                return [('test', make.VOICE['preset'])]
            def infer(self, text, **kwargs):
                calls.append(text)
                return .1*np.sin(np.arange(48000)*.1).astype('float32')
        with patch.dict('sys.modules', {'vieneu':SimpleNamespace(Vieneu=FakeVoice)}), patch.object(make.subprocess, 'run') as run:
            timeline = make.voices(story, out)
            self.assertFalse(timeline['speed_transform'])
            self.assertEqual(len(calls), 2)
            self.assertEqual(len(run.call_args_list), 1)
            self.assertFalse(any('atempo' in str(c) for c in run.call_args_list))
            story['scenes'][0]['id'] = 'reordered'
            story['scenes'][0]['beats'].reverse()
            make.voices(story, out)
            self.assertEqual(len(calls), 2)

    def test_invalid_config_stops(self):
        for config in [dict(speed=0), dict(speed=float('nan')), dict(pause=-1), dict(precision='int8'), dict(unknown=True)]:
            with self.subTest(config=config):
                self.story['voice'] = config
                with self.assertRaises(ValueError):
                    self.load()

    def test_wrong_scenes_and_duplicate_ids(self):
        self.story['scenes'].append(copy.deepcopy(self.story['scenes'][0]))
        with self.assertRaisesRegex(ValueError, 'Trùng id'):
            self.load()
        self.story['scenes'].pop()
        self.story['scenes'][0]['type'] = 'unused'
        with self.assertRaisesRegex(ValueError, 'chưa hỗ trợ'):
            self.load()

    def test_caption_overflow(self):
        self.story['scenes'][0]['beats'][0]['subtitle'] = 'quá dài ' * 60
        with self.assertRaisesRegex(ValueError, 'hai dòng'):
            self.load()

    def set_log(self):
        (self.root/'evidence.json').write_text(json.dumps(dict(run='fixture', log=[dict(giay=.1,dong='SENT   ID-7  payload'),dict(giay=.2,dong='READ   ID-7  payload')])))
        self.story['evidence'] = 'evidence.json'
        self.story['scenes'][0].update(type='log', visual=dict(indices=[0,1], labels=['A','B'], highlight_word=1, source_label='Evidence',run_label='Run'))

    def test_logs_are_exact_and_sources_hashed(self):
        self.set_log()
        story, sources = self.load()
        visual = story['scenes'][0]['visual']
        self.assertEqual(visual['rows'][0]['dong'], 'SENT   ID-7  payload')
        self.assertEqual(visual['highlight'], 'ID-7')
        self.assertEqual(len(sources), 1)
        timeline = make.draft_timeline(story)
        draw.frame(story, timeline['scenes'][0], 0, 1, timeline)
        self.story['scenes'][0]['visual']['rows'] = ['forged']
        with self.assertRaisesRegex(ValueError, 'không hỗ trợ'):
            self.load()

    def test_bad_log_index(self):
        self.set_log()
        self.story['scenes'][0]['visual']['indices'] = [-1,99]
        with self.assertRaisesRegex(ValueError, 'ngoài phạm vi'):
            self.load()

    def test_code_from_file_only(self):
        (self.root/'app.py').write_text('first\n    print("ok")\nlast\n')
        self.story['scenes'][0].update(type='code', visual=dict(source='app.py',start_line=2,end_line=2,source_label='app.py'))
        story, sources = self.load()
        self.assertEqual(story['scenes'][0]['visual']['lines'], ['    print("ok")'])
        self.assertEqual(len(sources), 1)
        timeline = make.draft_timeline(story)
        draw.frame(story, timeline['scenes'][0], 0, 1, timeline)
        self.story['scenes'][0]['visual']['lines'] = ['forged']
        with self.assertRaisesRegex(ValueError, 'không hỗ trợ'):
            self.load()
        self.story['scenes'][0]['visual'].pop('lines')
        self.story['scenes'][0]['visual']['end_line'] = 99
        with self.assertRaisesRegex(ValueError, 'file thật'):
            self.load()

    def test_missing_source_stops(self):
        self.story['evidence'] = 'missing.json'
        with self.assertRaisesRegex(ValueError, 'Không tìm thấy'):
            self.load()


if __name__ == '__main__':
    unittest.main()
