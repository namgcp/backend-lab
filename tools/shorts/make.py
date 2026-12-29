#!/usr/bin/env python3
"""Build one data-only short with the installed local toolchain."""
import sys
sys.dont_write_bytecode = True
import argparse
import copy
import hashlib
import json
import math
import os
from pathlib import Path
import re
import subprocess
from datetime import datetime, timezone
from difflib import SequenceMatcher
from importlib.metadata import version

import imageio_ffmpeg
import numpy as np
from PIL import Image
import soundfile as sf
import draw

VOICE = dict(preset='Hải Đăng', engine='vieneu', version='3.9.2', backend='onnx', precision='fp32', speed=1.0,
             pause=.12, scene_pause=.22, trim_start=.035, trim_end=.055, seed=17)
TYPES = {'flow', 'direct_error', 'log', 'code', 'recap', 'question'}
FF = imageio_ffmpeg.get_ffmpeg_exe()


def require(condition, message):
    if not condition:
        raise ValueError(message)


def save(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def keys(value, required, optional=()):
    require(isinstance(value, dict), 'Cần một object JSON')
    require(set(required) <= value.keys(), f'Thiếu trường: {set(required)-value.keys()}')
    require(value.keys() <= set(required) | set(optional), f'Trường không hỗ trợ: {value.keys()-set(required)-set(optional)}')


def nonempty(value):
    require(isinstance(value, str) and value.strip() and '\n' not in value, f'Cần chuỗi một dòng không rỗng: {value!r}')


def number(value, low, high, label):
    require(type(value) in (int, float) and math.isfinite(value) and low <= value <= high, f'{label} phải trong [{low}, {high}]')


def source_path(root, relative):
    nonempty(relative)
    require(not Path(relative).is_absolute(), 'Đường dẫn nguồn phải tương đối với thư mục video')
    path = (root/relative).resolve()
    require(path.is_file(), f'Không tìm thấy nguồn: {path}')
    require(not path.is_relative_to(root/'artifacts'), 'Nguồn không được nằm trong artifacts/')
    return path


def check_actor(data):
    keys(data, ['icon', 'label'], ['screen', 'button', 'off'])
    require(data['icon'] in ('phone', 'shop', 'kafka'), 'icon chỉ hỗ trợ phone/shop/kafka')
    for key in ('label', 'screen', 'button') if data['icon'] == 'phone' else ('label', 'off'):
        nonempty(data.get(key))


def check_nodes(nodes, count):
    require(isinstance(nodes, list) and len(nodes) == count, f'Cần {count} nút')
    for node in nodes:
        keys(node, ['label', 'sub'])
        for value in node.values():
            nonempty(value)


def load_story(root):
    story = json.loads((root/'story.json').read_text(encoding='utf-8'))
    keys(story, ['title', 'brand', 'strapline', 'episode', 'scenes'], ['voice', 'evidence', 'checks'])
    for key in ('title', 'brand', 'strapline', 'episode'):
        nonempty(story[key])
    keys(story.get('voice', {}), [], VOICE)
    story['voice'] = VOICE | story.get('voice', {})
    voice = story['voice']
    for key in ('engine', 'version', 'backend', 'precision'):
        require(voice[key] == VOICE[key], f'Chỉ hỗ trợ {key}={VOICE[key]}')
    nonempty(voice['preset'])
    number(voice['speed'], .5, 2, 'speed')
    for key in ('pause', 'scene_pause', 'trim_start', 'trim_end'):
        number(voice[key], 0, 1, key)
    require(type(voice['seed']) is int and voice['seed'] >= 0, 'seed phải là số nguyên không âm')
    checks = story.setdefault('checks', {})
    keys(checks, [], ['duration', 'terms'])
    checks.setdefault('duration', [45, 90])
    checks.setdefault('terms', [])
    require(isinstance(checks['duration'], list) and len(checks['duration']) == 2, 'duration cần [min, max]')
    low, high = checks['duration']
    number(low, 1, 180, 'duration min')
    number(high, low, 180, 'duration max')
    require(isinstance(checks['terms'], list), 'terms cần một danh sách')
    for term in checks['terms']:
        nonempty(term)
    sources, evidence = {}, None
    if 'evidence' in story:
        path = source_path(root, story['evidence'])
        sources[str(path)] = digest(path)
        evidence = json.loads(path.read_text())
        require(isinstance(evidence.get('log'), list) and isinstance(evidence.get('run'), str), 'Evidence cần run và log[]')
    require(isinstance(story['scenes'], list) and 1 <= len(story['scenes']) <= 12, 'Cần 1–12 cảnh')
    ids = set()
    for scene in story['scenes']:
        keys(scene, ['id', 'type', 'label', 'title', 'tag', 'beats', 'visual'])
        require(isinstance(scene['id'], str) and re.fullmatch(r'[a-z0-9_-]+', scene['id']), 'id chỉ dùng a-z, 0-9, _ và -')
        require(scene['id'] not in ids, f"Trùng id: {scene['id']}")
        ids.add(scene['id'])
        require(scene['type'] in TYPES, f"Loại cảnh chưa hỗ trợ: {scene['type']}")
        for key in ('label', 'tag'):
            nonempty(scene[key])
        require(isinstance(scene['title'], list) and 1 <= len(scene['title']) <= 2, 'title cần 1–2 dòng')
        for line in scene['title']:
            nonempty(line)
        require(isinstance(scene['beats'], list) and 1 <= len(scene['beats']) <= 8, 'Mỗi cảnh cần 1–8 câu')
        for beat in scene['beats']:
            keys(beat, ['text'], ['subtitle', 'pause'])
            nonempty(beat['text'])
            require(len(beat['text']) <= 180, 'Tách lời đọc dài thành nhiều câu (tối đa 180 ký tự/câu)')
            beat.setdefault('subtitle', beat['text'])
            nonempty(beat['subtitle'])
            require(len(draw.wrap(beat['subtitle'])) <= 2, f"Phụ đề quá hai dòng: {beat['subtitle']}")
            if 'pause' in beat:
                number(beat['pause'], 0, 1, 'beat.pause')
        data, kind = scene['visual'], scene['type']
        if kind in ('flow', 'recap'):
            require(isinstance(data, dict), 'visual cần object')
            mode = data.get('mode')
            require(mode in ('pair', 'send', 'store', 'read'), 'flow.mode cần pair/send/store/read')
            require(kind != 'recap' or mode == 'send', 'recap dùng mode=send')
            if mode == 'pair':
                keys(data, ['mode', 'actors', 'note'])
            elif mode == 'store':
                keys(data, ['mode', 'label', 'sub', 'payload', 'note'])
            elif mode == 'read':
                keys(data, ['mode', 'nodes', 'payload', 'request', 'retained'])
                check_nodes(data['nodes'], 2)
            else:
                keys(data, ['mode', 'nodes', 'steps', 'focus'])
                require(isinstance(data['focus'], list) and len(data['focus']) == len(scene['beats']) and all(type(i) is int and 0 <= i <= 2 for i in data['focus']), 'focus cần một chỉ số nút 0–2 cho mỗi câu')
                check_nodes(data['nodes'], 3)
                require(isinstance(data['steps'], list) and len(data['steps']) == 3, 'steps cần 3 nhãn')
                for step in data['steps']:
                    nonempty(step)
        elif kind == 'direct_error':
            keys(data, ['actors', 'error', 'note'])
            require(data['actors'][1].get('icon') == 'shop', 'direct_error: bên nhận dùng icon shop để thể hiện tắt')
        elif kind == 'question':
            keys(data, ['actors', 'question', 'next'])
            require(data['actors'][0].get('icon') in ('shop', 'kafka'), 'question: bên tắt dùng icon shop hoặc kafka')
        elif kind == 'log':
            keys(data, ['indices', 'labels', 'highlight_word', 'source_label', 'run_label'])
            require(evidence is not None, 'Cảnh log cần đường dẫn evidence')
            require(isinstance(data['indices'], list) and len(data['indices']) == 2, 'Cảnh log hỗ trợ đúng 2 dòng')
            require(isinstance(data['labels'], list) and len(data['labels']) == 2, 'Cần 2 nhãn log')
            for label in data['labels']:
                nonempty(label)
            for index in data['indices']:
                require(type(index) is int and 0 <= index < len(evidence['log']), f'Chỉ số log ngoài phạm vi: {index}')
            data['rows'] = [copy.deepcopy(evidence['log'][i]) for i in data['indices']]
            for row in data['rows']:
                nonempty(row.get('dong'))
                number(row.get('giay'), 0, 1e9, 'log.giay')
            words = data['rows'][0]['dong'].split()
            index = data['highlight_word']
            require(type(index) is int and 0 <= index < len(words), 'highlight_word ngoài phạm vi')
            data['highlight'] = words[index]
            require(all(data['highlight'] in row['dong'] for row in data['rows']), 'Từ cần nhấn không xuất hiện trong cả hai log')
            data['run'] = evidence['run']
        elif kind == 'code':
            keys(data, ['source', 'start_line', 'end_line', 'source_label'], ['focus'])
            path = source_path(root, data['source'])
            sources[str(path)] = digest(path)
            lines = path.read_text().splitlines()
            a, b = data['start_line'], data['end_line']
            require(type(a) is int and type(b) is int and 1 <= a <= b <= len(lines) and b-a < 10, 'Code cần 1–10 dòng, chỉ số từ 1 trong file thật')
            data['lines'] = lines[a-1:b]
            data.setdefault('focus', [min(i, b-a) for i in range(len(scene['beats']))])
            require(isinstance(data['focus'], list) and len(data['focus']) == len(scene['beats']) and all(type(i) is int and 0 <= i <= b-a for i in data['focus']), 'focus của code cần một chỉ số dòng (từ 0) cho mỗi câu')
        if 'actors' in data:
            require(isinstance(data['actors'], list) and len(data['actors']) == 2, 'Cần đúng 2 bên')
            for actor in data['actors']:
                check_actor(actor)
        for value in data.values():
            if isinstance(value, str):
                nonempty(value)
    spoken = ' '.join(b['text'] for s in story['scenes'] for b in s['beats'])
    for term in checks['terms']:
        require(term.casefold() in spoken.casefold(), f'Từ ASR cần kiểm tra chưa có trong lời đọc: {term}')
    return story, sources


def draft_timeline(story):
    scenes, cursor = copy.deepcopy(story['scenes']), 0
    for scene in scenes:
        scene['start'] = cursor
        for beat in scene['beats']:
            beat.update(start=cursor, speech_end=cursor+1.8, end=cursor+2)
            cursor += 2
        scene['end'] = cursor
    return dict(scenes=scenes, duration=cursor, timing='preview only; not measured')


def previews(story, timeline, out):
    target = out/'frames'
    target.mkdir(exist_ok=True)
    images = []
    for i, scene in enumerate(timeline['scenes']):
        for j, beat in enumerate(scene['beats']):
            at = (beat['start']+beat['speech_end'])/2
            im = draw.frame(story, scene, i, at, timeline)
            im.save(target/f'{i+1:02}-{scene["id"]}-{j+1:02}.png')
        images.append(draw.frame(story, scene, i, (scene['start']+scene['end'])/2, timeline))
    draw.storyboard(images, out/'storyboard.jpg')


def voice_key(text, config, take=0):
    # Scene ID/order is deliberately absent. Processing revision invalidates old clips.
    return hashlib.sha256(json.dumps(dict(text=text, voice=config, processing=1, **({"take": take} if take else {})), sort_keys=True, ensure_ascii=False).encode()).hexdigest()


def voices(story, out, takes=None):
    require(version('vieneu') == story['voice']['version'], 'Sai phiên bản vieneu; cần 3.9.2 trong .venv')
    from vieneu import Vieneu
    config = story['voice']
    tts = Vieneu(backend=config['backend'], device='cpu', precision=config['precision'], threads=6)
    require(any(v[1] == config['preset'] for v in tts.list_preset_voices()), f"Không có preset {config['preset']}")
    sr, cursor, clips = tts.sample_rate, 0, []
    scenes = copy.deepcopy(story['scenes'])
    cache = out/'voice-cache'
    cache.mkdir(exist_ok=True)
    for scene in scenes:
        scene['start'] = cursor/sr
        for i, beat in enumerate(scene['beats']):
            key = voice_key(beat['text'], config, (takes or {}).get((scene['id'], i), 0))
            path = cache/f'{key}.wav'
            if path.exists():
                wav, rate = sf.read(path, dtype='float32')
                require(rate == sr, f'Cache sai sample rate: {path}')
            else:
                np.random.seed((int(key[:8], 16)+config['seed']) % (2**32))
                wav = np.asarray(tts.infer(beat['text'], voice=config['preset']), dtype=np.float32).reshape(-1)
                indices = np.flatnonzero(np.abs(wav) > .004)
                require(len(indices) > 0, f"Giọng rỗng: {beat['text']}")
                wav = wav[max(0, indices[0]-round(config['trim_start']*sr)):min(len(wav), indices[-1]+round(config['trim_end']*sr)+1)]
                # At 1.0, do not invoke any speed, pitch, or duration transform.
                if config['speed'] != 1.0:
                    raw = out/'tempo-input.wav'
                    sf.write(raw, wav, sr, subtype='PCM_24')
                    result = subprocess.run([FF, '-v', 'error', '-i', str(raw), '-af', f"atempo={config['speed']}", '-f', 'f32le', '-ar', str(sr), 'pipe:1'], check=True, capture_output=True)
                    wav = np.frombuffer(result.stdout, dtype=np.float32)
                    raw.unlink()
                sf.write(path, wav, sr, subtype='PCM_24')
                save(path.with_suffix('.json'), dict(text=beat['text'], voice=config, samples=len(wav), sample_rate=sr))
            require(wav.ndim == 1 and len(wav) > .3*sr and np.isfinite(wav).all(), f'Giọng không hợp lệ: {path}')
            pause = beat.get('pause', config['scene_pause'] if i == len(scene['beats'])-1 else config['pause'])
            beat.update(start=cursor/sr, speech_end=(cursor+len(wav))/sr, file=str(path.relative_to(out)))
            clips.extend([wav, np.zeros(round(sr*pause), dtype=np.float32)])
            cursor += len(wav)+round(sr*pause)
            beat['end'] = cursor/sr
            print(f"  {scene['id']} / {i+1}: {len(wav)/sr:.2f}s", flush=True)
        scene['end'] = cursor/sr
    timeline = dict(voice=config, scenes=scenes, duration=cursor/sr, sample_rate=sr, speed_transform=config['speed'] != 1.0)
    save(out/'timeline.json', timeline)
    lo, hi = story['checks']['duration']
    require(lo <= cursor/sr <= hi, f'Thời lượng {cursor/sr:.2f}s ngoài [{lo}, {hi}]; sửa lời đọc trong story')
    sf.write(out/'narration-raw.wav', np.concatenate(clips), sr, subtype='PCM_24')
    subprocess.run([FF, '-v', 'error', '-y', '-i', str(out/'narration-raw.wav'), '-af', 'loudnorm=I=-16:TP=-1.5:LRA=7', '-ar', '48000', '-c:a', 'pcm_s24le', str(out/'narration.wav')], check=True)
    return timeline


def stamp(seconds):
    ms = round(seconds*1000)
    h, ms = divmod(ms, 3600000)
    m, ms = divmod(ms, 60000)
    s, ms = divmod(ms, 1000)
    return f'{h:02}:{m:02}:{s:02},{ms:03}'


def subtitle_text(timeline):
    rows = []
    for scene in timeline['scenes']:
        for beat in scene['beats']:
            rows.append(f"{len(rows)+1}\n{stamp(beat['start'])} --> {stamp(beat['end'])}\n"+'\n'.join(draw.wrap(beat['subtitle'])))
    return '\n\n'.join(rows)+'\n'


def normalize(text):
    return re.findall(r'\w+', text.casefold())


def count(term, text):
    return len(re.findall(r'(?<!\w)'+re.escape(term)+r'(?!\w)', text, re.I))


def asr(story, timeline, out):
    import soxr
    from faster_whisper import WhisperModel
    wav, sr = sf.read(out/'narration.wav', dtype='float32')
    model = WhisperModel('small', device='cpu', compute_type='int8', cpu_threads=4, local_files_only=True)
    # No prompt containing the expected brand: recognition must stand on its own.
    segments, _ = model.transcribe(soxr.resample(wav, sr, 16000), language='vi', beam_size=5, word_timestamps=True, condition_on_previous_text=False)
    rows, words = [], []
    for seg in segments:
        row = dict(start=seg.start, end=seg.end, text=seg.text, words=[dict(text=w.word, start=w.start, end=w.end) for w in seg.words])
        rows.append(row)
        words.extend(row['words'])
        print(f'  ASR {seg.start:.2f}–{seg.end:.2f}: {seg.text}', flush=True)
    expected = ' '.join(b['text'] for s in timeline['scenes'] for b in s['beats'])
    recognized = ' '.join(r['text'] for r in rows)
    similarity = SequenceMatcher(None, normalize(expected), normalize(recognized), autojunk=False).ratio()
    checks = []
    for scene in timeline['scenes']:
        for i, beat in enumerate(scene['beats']):
            got = ' '.join(w['text'] for w in words if beat['start']-.15 <= (w['start']+w['end'])/2 <= beat['speech_end']+.15)
            ratio = SequenceMatcher(None, normalize(beat['text']), normalize(got), autojunk=False).ratio()
            missing = [t for t in story['checks']['terms'] if count(t, got) < count(t, beat['text'])]
            checks.append(dict(scene=scene['id'], beat=i, start=beat['start'], expected=beat['text'], recognized=got,
                               similarity=ratio, missing_terms=missing, listen=ratio < .6 or bool(missing)))
    terms = {}
    for term in story['checks']['terms']:
        terms[term] = dict(expected=count(term, expected), recognized=count(term, recognized))
    result = dict(model='faster-whisper/small/int8/local', prompt=None, segments=rows, similarity=similarity,
                  beats=checks, terms=terms, human_listening_review=False)
    result['passed'] = similarity >= .85 and not any(c['listen'] for c in checks)
    save(out/'asr-review.json', result)
    return result


def voice_and_review(story, out):
    """Đọc lại tối đa hai lần riêng những câu ASR nghe không rõ, rồi giao phần còn lại cho người nghe."""
    takes = {}
    for attempt in range(3):
        timeline = voices(story, out, takes)
        print('Kiểm tra ASR local…', flush=True)
        review = asr(story, timeline, out)
        doubtful = [(c['scene'], c['beat']) for c in review['beats'] if c['listen']]
        if not doubtful or attempt == 2:
            return timeline, review
        print(f'Đọc lại {len(doubtful)} câu nghe chưa rõ…', flush=True)
        for key in doubtful:
            takes[key] = takes.get(key, 0)+1


def render(story, timeline, out):
    frames = math.ceil(timeline['duration']*draw.FPS)
    args = [FF, '-v', 'warning', '-y', '-f', 'rawvideo', '-vcodec', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '1080x1920', '-r', '30', '-i', 'pipe:0', '-i', str(out/'narration.wav'), '-map', '0:v:0', '-map', '1:a:0', '-c:v', 'libx264', '-preset', 'fast', '-crf', '18', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-af', 'apad', '-t', str(frames/30), '-movflags', '+faststart', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', str(out/'video.mp4')]
    with (out/'encode.log').open('w') as log:
        proc = subprocess.Popen(args, stdin=subprocess.PIPE, stderr=log)
        try:
            index = 0
            for f in range(frames):
                t = f/30
                while index < len(timeline['scenes'])-1 and t >= timeline['scenes'][index]['end']:
                    index += 1
                im = draw.frame(story, timeline['scenes'][index], index, t, timeline)
                proc.stdin.write(im.tobytes())
                if f % 300 == 0:
                    print(f'  Dựng {f}/{frames} khung', flush=True)
            proc.stdin.close()
            require(proc.wait() == 0, 'Mã hóa thất bại; xem encode.log')
        except BaseException:
            proc.kill()
            proc.wait()
            raise
    save(out/'production.json', dict(frames=frames, fps=30, duration=frames/30, music=False, sources=[s['visual'] for s in timeline['scenes'] if s['type'] in ('log','code')]))
    return frames


def verify(root, story, sources, timeline, frames, out, review):
    video = out/'video.mp4'
    probe = subprocess.run([FF, '-hide_banner', '-i', str(video)], capture_output=True, text=True)
    (out/'media-info.txt').write_text(probe.stderr)
    for spec in ('Video: h264', '1080x1920', '30 fps', 'yuv420p', 'Audio: aac', '48000 Hz', 'mono'):
        require(spec in probe.stderr, f'MP4 thiếu thông số {spec}')
    decoded = subprocess.run([FF, '-v', 'error', '-xerror', '-err_detect', 'explode', '-i', str(video), '-map', '0:v:0', '-map', '0:a:0', '-progress', 'pipe:1', '-nostats', '-f', 'null', '-'], capture_output=True, text=True, timeout=180)
    (out/'decode.log').write_text(decoded.stdout+decoded.stderr)
    require(decoded.returncode == 0 and not decoded.stderr.strip(), f'Giải mã lỗi: {decoded.stderr}')
    counts = re.findall(r'^frame=(\d+)$', decoded.stdout, re.M)
    require(counts and int(counts[-1]) == frames, 'Sai số khung hình giải mã')
    require(abs(frames/30-timeline['duration']) <= 1/30+.001, 'Timeline lệch hình/tiếng')
    require((out/'subtitles.vi.srt').read_text() == subtitle_text(timeline), 'SRT khác timeline')
    cursor = 0
    for scene in timeline['scenes']:
        for beat in scene['beats']:
            require(abs(beat['start']-cursor) < 1e-6 and beat['start'] < beat['speech_end'] <= beat['end'], 'Phụ đề sai thứ tự/thời gian')
            cursor = beat['end']
    for path, sha in sources.items():
        require(digest(Path(path)) == sha, f'Nguồn đã đổi khi dựng: {path}')
    fresh, _ = load_story(root)
    require(fresh == story, 'Story hoặc bằng chứng đã đổi khi dựng')
    audio = subprocess.run([FF, '-v', 'error', '-i', str(video), '-vn', '-f', 'f32le', '-ac', '1', '-ar', '48000', 'pipe:1'], capture_output=True, check=True)
    samples = np.frombuffer(audio.stdout, dtype=np.float32)
    require(np.isfinite(samples).all() and np.max(np.abs(samples)) < 1, 'AAC bị clipping/NaN')
    require(abs(len(samples)/48000-frames/30) < .08, 'Thời lượng AAC lệch MP4')
    result = subprocess.run([FF, '-hide_banner', '-i', str(video), '-vn', '-af', 'loudnorm=I=-16:TP=-1.5:LRA=7:print_format=json', '-f', 'null', '-'], capture_output=True, text=True, check=True)
    loud, _ = json.JSONDecoder().raw_decode(result.stderr[result.stderr.rfind('{'):])
    require(-18 <= float(loud['input_i']) <= -14 and float(loud['input_tp']) < 0, 'Âm lượng AAC ngoài giới hạn')
    folder = out/'decoded-frames'
    folder.mkdir(exist_ok=True)
    images = []
    for i, scene in enumerate(timeline['scenes']):
        path = folder/f'{i+1:02}-{scene["id"]}.png'
        subprocess.run([FF, '-v', 'error', '-y', '-ss', str((scene['start']+scene['end'])/2), '-i', str(video), '-frames:v', '1', str(path)], check=True)
        with Image.open(path) as image:
            images.append(image.copy())
    draw.storyboard(images, out/'storyboard.jpg')
    files = [video, out/'subtitles.vi.srt', out/'storyboard.jpg', out/'narration.wav', root/'story.json']
    result = dict(passed=True, full_decode='passed', frames=frames, duration=frames/30, resolution=[1080,1920], fps=30,
                  codecs='H.264/yuv420p, AAC/48000 Hz/mono', voice=story['voice'], speed_transform=timeline['speed_transform'],
                  loudness_lufs=float(loud['input_i']), true_peak_dbtp=float(loud['input_tp']), asr_similarity=review['similarity'],
                  asr_terms=review['terms'], asr_passed=review['passed'],
                  listen_again=[dict(at=round(c['start'], 1), text=c['expected'], heard=c['recognized']) for c in review['beats'] if c['listen']], all_frame_text_bounds='passed', source_sha256=sources,
                  sha256={p.name:digest(p) for p in files}, human_listening_review=False,
                  tool_sha256={p.name:digest(p) for p in Path(__file__).parent.glob('*.py')})
    save(out/'validation.json', result)
    print(f"ĐẠT: {frames/30:.3f}s; ASR {review['similarity']:.1%}; {out/'video.mp4'}", flush=True)
    for c in result['listen_again']:
        print(f"CẦN NGHE KỸ ở giây {c['at']}: “{c['text']}” (máy nghe: “{c['heard'].strip()}”)", flush=True)
    if not review['passed'] and not result['listen_again']:
        print('CẦN NGHE KỸ toàn bài: máy nhận dạng khớp thấp.', flush=True)


def main():
    parser = argparse.ArgumentParser(description='Dựng video từ story.json bằng công cụ local')
    parser.add_argument('video_dir', type=Path)
    parser.add_argument('--preview', action='store_true', help='Chỉ kiểm tra story và dựng PNG/storyboard; không TTS/ASR/MP4')
    args = parser.parse_args()
    root = args.video_dir.resolve()
    out = root/'artifacts'
    stage = 'kiểm tra story'
    try:
        story, sources = load_story(root)
        require(not out.is_symlink(), 'artifacts không được là symlink')
        artifacts_existed = out.exists()
        out.mkdir(exist_ok=True)
        if args.preview:
            preview = out/'preview'
            preview.mkdir(exist_ok=True)
            previews(story, draft_timeline(story), preview)
            print(f'Preview đạt (thời gian ước lượng): {preview/"storyboard.jpg"}')
            return 0
        (out/'validation.json').unlink(missing_ok=True)
        (out/'failure.json').unlink(missing_ok=True)
        save(out/'build-info.json', dict(started_utc=datetime.now(timezone.utc).isoformat(),
             artifacts_existed_at_start=artifacts_existed,
             voice_cache_entries_at_start=len(list((out/'voice-cache').glob('*.wav'))),
             command=f'.venv/bin/python tools/shorts/make.py {args.video_dir}'))
        for name in ('tmp', 'cache'):
            (out/name).mkdir(exist_ok=True)
        os.environ.update(HF_HUB_OFFLINE='1', HF_HUB_DISABLE_TELEMETRY='1', HF_HUB_CACHE=str(Path.home()/'.cache/huggingface/hub'),
                          TMPDIR=str(out/'tmp'), XDG_CACHE_HOME=str(out/'cache'), MPLCONFIGDIR=str(out/'cache'), NUMBA_CACHE_DIR=str(out/'cache'))
        previews(story, draft_timeline(story), out)
        for name in ('video.mp4', 'asr-review.json'):
            (out/name).unlink(missing_ok=True)
        stage = 'tạo giọng'
        print('Tạo giọng local…', flush=True)
        timeline, review = voice_and_review(story, out)
        (out/'subtitles.vi.srt').write_text(subtitle_text(timeline), encoding='utf-8')
        previews(story, timeline, out)
        stage = 'dựng MP4'
        frames = render(story, timeline, out)
        stage = 'giải mã và kiểm tra'
        verify(root, story, sources, timeline, frames, out, review)
    except Exception as exc:
        message = f'DỪNG ở bước {stage}: {type(exc).__name__}: {exc}'
        if out.is_dir() and not out.is_symlink() and not args.preview:
            (out/'validation.json').unlink(missing_ok=True)
            save(out/'failure.json', dict(stage=stage, error=str(exc), passed=False))
        print(message, file=sys.stderr, flush=True)
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
