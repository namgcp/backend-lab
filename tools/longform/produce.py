"""Local narration and motion renderer for approved landscape lessons."""
import copy
import hashlib
import importlib
import importlib.util
import inspect
import json
import math
import multiprocessing
import os
import re
from pathlib import Path
import subprocess
import traceback
import sys

import imageio_ffmpeg
import numpy as np
import soundfile as sf
from PIL import Image, ImageDraw
import diner
import minimal

FF = imageio_ffmpeg.get_ffmpeg_exe()
REPO = Path(__file__).resolve().parents[2]


def save(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n')


def speech_module():
    sys.path.insert(0, str(REPO / 'tools/shorts'))
    spec = importlib.util.spec_from_file_location('local_speech', REPO / 'tools/shorts/make.py')
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def setup(out):
    out.mkdir(exist_ok=True)
    for name in ('tmp', 'cache'):
        (out/name).mkdir(exist_ok=True)
    os.environ.update(HF_HUB_OFFLINE='1', HF_HUB_DISABLE_TELEMETRY='1',
                      HF_HUB_CACHE=str(Path.home()/'.cache/huggingface/hub'),
                      TMPDIR=str(out/'tmp'), XDG_CACHE_HOME=str(out/'cache'),
                      MPLCONFIGDIR=str(out/'cache'), NUMBA_CACHE_DIR=str(out/'cache'))


# Nhịp nghỉ (giây) của kiểu diner-v1: trong đoạn, sau câu hỏi, hết đoạn, hết cảnh.
PAUSES = dict(sentence=.3, question=.55, paragraph=.75, scene=1.1)


def pace(story, root):
    """Gắn nhịp nghỉ theo đoạn văn của lời gốc và lượt đọc được chọn cho câu khó nghe."""
    ends = json.loads((root/'pacing.json').read_text())['paragraph_ends']
    for scene in story['scenes']:
        for i, beat in enumerate(scene['beats']):
            beat['pause'] = PAUSES['scene' if i == len(scene['beats'])-1 else 'paragraph' if i in ends[scene['id']]
                                   else 'question' if beat['text'].endswith('?') else 'sentence']
    takes = root/'voice-takes.json'
    chosen = json.loads(takes.read_text()) if takes.exists() else {}
    return {(k.split('/')[0], int(k.split('/')[1])): v for k, v in chosen.items()}


def narration(story, out, takes=None):
    setup(out)
    speech = speech_module()
    runtime = copy.deepcopy(story)
    runtime['voice'] = dict(speech.VOICE, pause=.25, scene_pause=.7)
    runtime['checks'] = dict(duration=[1, 2400], terms=['Kafka'])
    print('Tạo giọng Hải Đăng local; giữ nguyên lời đã duyệt…', flush=True)
    timeline = speech.voices(runtime, out, takes)
    if takes is not None:  # Nhịp nghỉ đã đặt theo đoạn văn, không giãn thêm.
        return timeline, runtime
    # Give diagrams and instructions breathing room without stretching the voice.
    sr = timeline['sample_rate']
    cursor, clips = 0, []
    for scene, planned in zip(timeline['scenes'], story['scenes']):
        natural = scene['end'] - scene['start']
        target = max(natural, min(planned['duration'], natural*1.15 + 1.5))
        extra = (target-natural)/len(scene['beats'])
        scene['start'] = cursor/sr
        for beat in scene['beats']:
            pause = beat['end']-beat['speech_end']+extra
            wav, rate = sf.read(out/beat['file'], dtype='float32')
            assert rate == sr
            beat['start'] = cursor/sr
            cursor += len(wav)
            beat['speech_end'] = cursor/sr
            silence = np.zeros(round(pause*sr), dtype='float32')
            cursor += len(silence)
            beat['end'] = cursor/sr
            clips.extend([wav, silence])
        scene['end'] = cursor/sr
    timeline['duration'] = cursor/sr
    save(out/'timeline.json', timeline)
    sf.write(out/'narration-raw.wav', np.concatenate(clips), sr, subtype='PCM_24')
    subprocess.run([FF, '-v', 'error', '-y', '-i', str(out/'narration-raw.wav'),
                    '-af', 'loudnorm=I=-16:TP=-1.5:LRA=7', '-ar', '48000',
                    '-c:a', 'pcm_s24le', str(out/'narration.wav')], check=True)
    print(f"Giọng hoàn tất: {timeline['duration']:.1f}s", flush=True)
    return timeline, runtime


# Phase changes follow the spoken explanation, rather than equal thirds.
CUES = {'hook-result': (1, 3), 'roles': (4, 8), 'prepare': (1, 6),
        'first-guide': (3, 6), 'baseline': (2, 7), 'problem': (2, 6),
        'journey': (3, 6), 'sent-vs-done': (2, 3), 'predict': (1, 5),
        'send-paused': (2, 7), 'resume': (1, 2), 'retained': (2, 6),
        'broker-stop': (3, 7), 'recover': (1, 3), 'compare': (3, 6),
        'tradeoff': (1, 2), 'investigate': (3, 5), 'exercise': (2, 4),
        'cleanup': (1, 2), 'recap': (1, 2)}


class Layers(minimal.Canvas):
    def __init__(self):
        super().__init__()
        self.tickets = []

    def ticket(self, x, y, order='DH-001', scale=1):
        self.tickets.append((x, y, order, scale))
        self.words.append(order)


def sprite(path, order, scale):
    c = minimal.Canvas()
    c.im = Image.new('RGBA', (math.ceil(205*scale)+10, math.ceil(128*scale)+15))
    c.d = ImageDraw.Draw(c.im)
    c.ticket(0, 0, order, scale)
    c.im.save(path)


def position_expr(points, times, axis):
    """Hold then ease a receipt to its next narrated state in 1.6 seconds."""
    result = str(points[-1][axis])
    for i in (2, 1):
        a, b, t = points[i-1][axis], points[i][axis], times[i]
        u = f'min(1,max(0,(t-{t:.6f})/1.6))'
        smooth = f'({u})*({u})*(3-2*({u}))'
        result = f'if(lt(t,{t+1.6:.6f}),{a}+({b-a})*({smooth}),{result})'
    return result


def segment(story, scene, number, evidence, directory, duration):
    directory.mkdir(exist_ok=True)
    times = [0] + [scene['beats'][i]['start']-scene['start'] for i in CUES[scene['id']]]
    layers = []
    inputs = []
    for phase in range(3):
        c = Layers()
        im, _ = minimal.render(story, scene, number, evidence, phase, canvas=c)
        path = directory/f'phase-{phase}.png'
        im.save(path)
        inputs.extend(['-loop', '1', '-framerate', '30', '-i', str(path)])
        layers.append(c.tickets)
    filters = [f"[0:v][1:v]overlay=enable='gte(t,{times[1]:.6f})'[p1]",
               f"[p1][2:v]overlay=enable='gte(t,{times[2]:.6f})'[p2]"]
    # Match repeated record representations across phases; a retained copy remains
    # in Kafka while the consumer's view moves out to the right.
    keys = []
    maps = []
    for tickets in layers:
        counts, mapping = {}, {}
        for x, y, order, scale in tickets:
            occurrence = counts.get(order, 0)
            counts[order] = occurrence+1
            key = (order, occurrence, scale)
            mapping[key] = (x, y)
            if key not in keys:
                keys.append(key)
        maps.append(mapping)
    previous = 'p2'
    for j, key in enumerate(keys):
        visible = [i for i in range(3) if key in maps[i]]
        first, last = min(visible), max(visible)
        positions = []
        for phase in range(3):
            if key in maps[phase]:
                positions.append(maps[phase][key])
            elif phase < first:
                # New consumer view starts at the retained record, where present.
                source = next((pos for k, pos in maps[max(0, first-1)].items() if k[0] == key[0]), maps[first][key])
                positions.append(source)
            else:
                positions.append(maps[last][key])
        path = directory/f'ticket-{j}.png'
        sprite(path, key[0], key[2])
        inputs.extend(['-loop', '1', '-framerate', '30', '-i', str(path)])
        start, end = times[first], times[last+1] if last < 2 else duration
        x, y = position_expr(positions, times, 0), position_expr(positions, times, 1)
        label = f't{j}'
        filters.append(f"[{previous}][{3+j}:v]overlay=x='{x}':y='{y}':enable='between(t,{start:.6f},{end:.6f})'[{label}]")
        previous = label
    # Gentle camera breathing keeps explanatory holds alive; no extra text.
    filters.append(f"[{previous}]scale=1958:1102,crop=1920:1080:x='19+10*sin(t/5)':y='11+7*sin(t/6)',fade=t=in:d=0.3,fade=t=out:st={max(0,duration-.3):.6f}:d=0.3,format=yuv420p[v]")
    output = directory/'scene.mp4'
    signature = hashlib.sha256(json.dumps(dict(scene=scene, duration=duration, revision=4), sort_keys=True).encode() + Path(__file__).read_bytes()+Path(minimal.__file__).read_bytes()).hexdigest()
    stamp = directory/'render-sha.txt'
    if output.exists() and stamp.exists() and stamp.read_text() == signature:
        return output
    cmd = [FF, '-v', 'warning', '-y', '-filter_complex_threads', '1', *inputs,
           '-filter_complex', ';'.join(filters), '-map', '[v]', '-an', '-t', str(duration),
           '-r', '30', '-c:v', 'h264_videotoolbox', '-b:v', '4500k',
           '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709',
           str(output)]
    with (directory/'encode.log').open('w') as log:
        subprocess.run(cmd, stderr=log, check=True)
    stamp.write_text(signature)
    return output


_film = {}


def _film_setup(timeline, evidence, module='party'):
    _film.update(scenes=timeline['scenes'], lunch=importlib.import_module(module).load(evidence['events']))


def _film_frame(f):
    t = f/30
    scenes = _film['scenes']
    scene = next((s for s in scenes if t < s['end']), scenes[-1])
    beats, start, end = scene['beats'], scene['start'], scene['end']
    i = next((i for i, b in enumerate(beats) if t < b['end']), len(beats)-1)
    q = i+min(1, (t-beats[i]['start'])/(beats[i]['speech_end']-beats[i]['start']))
    im = diner.draw(scene, (t-start)/(end-start), _film['lunch'], q, t-start)
    k = min(1, (t-start)/.25, (end-t)/.25)
    if k < 1:
        im = Image.blend(Image.new('RGB', im.size, diner.PAPER), im, max(0, k))
    return im.tobytes()


def _film_try(f):
    try:
        return _film_frame(f)
    except Exception:
        return f'Lỗi vẽ khung {f}:\n{traceback.format_exc()}'


def film(timeline, evidence, target, module='party'):
    """diner-v1: mỗi khung hình bám vị trí câu đang đọc, vẽ song song rồi mã hóa."""
    frames = round(timeline['duration']*30)
    cmd = [FF, '-v', 'warning', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '1920x1080', '-r', '30', '-i', 'pipe:0',
           '-vf', 'scale=out_color_matrix=bt709', '-c:v', 'libx264', '-preset', 'fast', '-crf', '18', '-pix_fmt', 'yuv420p',
           '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', str(target)]
    with multiprocessing.Pool(max(2, (os.cpu_count() or 4)-3), _film_setup, (timeline, evidence, module)) as pool, \
            subprocess.Popen(cmd, stdin=subprocess.PIPE) as proc:
        for f, data in enumerate(pool.imap(_film_try, range(frames), chunksize=8)):
            if isinstance(data, str):
                print(data, flush=True)
                proc.kill()
                os._exit(1)  # pool.terminate() từng treo khi hàng đợi còn đầy.
            proc.stdin.write(data)
            if f % 900 == 0:
                print(f'  Dựng {f}/{frames} khung', flush=True)
        proc.stdin.close()
        if proc.wait():
            raise RuntimeError('Mã hóa thất bại')


def captions(timeline, speech):
    return '\n\n'.join(f"{i}\n{speech.stamp(b['start'])} --> {speech.stamp(b['speech_end'])}\n{b['text']}"
                         for i, b in enumerate((b for s in timeline['scenes'] for b in s['beats']), 1))+'\n'


def verify(root, timeline, review, out, fingerprint):
    video = out/'video.mp4'
    info = subprocess.run([FF, '-hide_banner', '-i', str(video)], capture_output=True, text=True).stderr
    (out/'media-info.txt').write_text(info)
    for value in ('1920x1080', '30 fps', 'Video: h264', 'yuv420p', 'Audio: aac', '48000 Hz', 'mono'):
        if value not in info:
            raise ValueError(f'MP4 thiếu {value}')
    decoded = subprocess.run([FF, '-v', 'error', '-xerror', '-i', str(video), '-progress', 'pipe:1',
                              '-nostats', '-f', 'null', '-'], capture_output=True, text=True, check=True)
    (out/'decode.log').write_text(decoded.stdout+decoded.stderr)
    if decoded.stderr.strip():
        raise ValueError(decoded.stderr)
    frames = int(re.findall(r'^frame=(\d+)$', decoded.stdout, re.M)[-1])
    if abs(frames/30-timeline['duration']) > len(timeline['scenes'])/30+.05:
        raise ValueError('Hình và tiếng lệch thời lượng')
    measured = subprocess.run([FF, '-hide_banner', '-i', str(video), '-vn', '-af',
                               'loudnorm=I=-16:TP=-1.5:LRA=7:print_format=json', '-f', 'null', '-'],
                              capture_output=True, text=True, check=True)
    loud, _ = json.JSONDecoder().raw_decode(measured.stderr[measured.stderr.rfind('{'):])
    if not -18 <= float(loud['input_i']) <= -14 or float(loud['input_tp']) >= 0:
        raise ValueError('Âm lượng ngoài giới hạn')
    if fingerprint != hashlib.sha256((root/'story.json').read_bytes()+(root/'evidence.json').read_bytes()).hexdigest():
        raise ValueError('Nội dung thay đổi trong khi dựng')
    listen = [dict(at=round(c['start'],1), text=c['expected'], heard=c['recognized']) for c in review['beats'] if c['listen']]
    save(out/'validation.json', dict(passed=True, full_decode='passed', duration=frames/30, frames=frames,
         resolution=[1920,1080], fps=30, music=False, burned_subtitles=False,
         voice=timeline['voice'], human_listening_review=False, asr_similarity=review['similarity'],
         asr_passed=review['passed'], listen_again=listen, loudness_lufs=float(loud['input_i']),
         true_peak_dbtp=float(loud['input_tp']), story_evidence_sha256=fingerprint,
         video_sha256=hashlib.sha256(video.read_bytes()).hexdigest()))
    print(f"ĐẠT: {frames/30:.1f}s; ASR {review['similarity']:.1%}; {video}", flush=True)
    for c in listen:
        print(f"CẦN NGHE KỸ ở giây {c['at']}: {c['text']} (máy nghe: {c['heard']})", flush=True)


def render_manifest(root, out):
    module = json.loads((root/'story.json').read_text()).get('drawing', 'party')
    # Verification-only changes need not re-encode a complete, identical render.
    sources = [narration, pace, _film_frame, film, Layers, sprite, position_expr, segment]
    key = hashlib.sha256(''.join(inspect.getsource(f) for f in sources).encode()
                         + Path(minimal.__file__).read_bytes()+Path(diner.__file__).read_bytes()+(Path(__file__).parent/f'{module}.py').read_bytes()).hexdigest()
    files = ['story.json', 'evidence.json']
    hashes = {name: hashlib.sha256((root/name).read_bytes()).hexdigest() for name in files}
    for name in ('video.mp4', 'timeline.json', 'narration.wav', 'asr-review.json'):
        hashes[name] = hashlib.sha256((out/name).read_bytes()).hexdigest()
    return dict(renderer=key, files=hashes)


def segments(story, timeline, evidence, out):
    directory = out/'segments'
    directory.mkdir(exist_ok=True)
    paths = []
    for number, scene in enumerate(timeline['scenes'], 1):
        duration = (round(scene['end']*30)-round(scene['start']*30))/30
        # Quantize cumulative boundaries so rounding never accumulates across scenes.
        print(f"Dựng cảnh {number:02}: {scene['id']} ({duration:.1f}s)…", flush=True)
        paths.append(segment(story, scene, number, evidence, directory/f'{number:02}', duration))
    concat = directory/'list.txt'
    concat.write_text(''.join(f"file '{p.relative_to(directory)}'\n" for p in paths))
    return ['-f', 'concat', '-safe', '0', '-i', str(concat)]


def build(root, story, sample=None):
    out = root/'artifacts'
    setup(out)
    motion = story['visual_style'] == 'diner-v1'
    if sample:
        # Bản nghe thử: thư mục riêng, dùng chung giọng đã tạo, không thay video chính.
        (out/'voice-cache').mkdir(exist_ok=True)
        out = out/'sample'
        setup(out)
        if not (out/'voice-cache').exists():
            (out/'voice-cache').symlink_to('../voice-cache')
        story = dict(story, scenes=story['scenes'][:sample])
    fingerprint = hashlib.sha256((root/'story.json').read_bytes()+(root/'evidence.json').read_bytes()).hexdigest()
    (out/'validation.json').unlink(missing_ok=True)
    manifest = out/'render-complete.json'
    done = all((out/name).exists() for name in ('render-complete.json', 'video.mp4', 'timeline.json', 'narration.wav', 'asr-review.json'))
    if done and json.loads(manifest.read_text()) == render_manifest(root, out):
        print('Kiểm tra lại MP4 đã dựng; nguồn và từng file đều khớp SHA-256…', flush=True)
        verify(root, json.loads((out/'timeline.json').read_text()),
               json.loads((out/'asr-review.json').read_text()), out, fingerprint)
        return
    takes = pace(story, root) if motion else None
    timeline, runtime = narration(story, out, takes)
    if not sample and not 720 <= timeline['duration'] <= 1080:
        raise ValueError(f"Giọng dài {timeline['duration']:.1f}s, ngoài 12–18 phút")
    speech = speech_module()
    (out/'subtitles.vi.srt').write_text(captions(timeline, speech))
    evidence = json.loads((root/'evidence.json').read_text())
    chapters = out/'chapters.txt'
    chapters.write_text(';FFMETADATA1\n'+''.join(f"[CHAPTER]\nTIMEBASE=1/1000\nSTART={round(s['start']*1000)}\nEND={round(s['end']*1000)}\ntitle={s['visual']['short_title']}\n" for s in timeline['scenes']))
    if motion:
        film(timeline, evidence, out/'film.mp4', story.get('drawing', 'party'))
        picture = ['-i', str(out/'film.mp4')]
    else:
        picture = segments(story, timeline, evidence, out)
    subprocess.run([FF, '-v', 'warning', '-y', *picture,
                    '-i', str(out/'narration.wav'), '-i', str(chapters), '-map', '0:v', '-map', '1:a',
                    '-map_metadata', '2', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000',
                    '-t', str(timeline['duration']), '-movflags', '+faststart', str(out/'video.mp4')], check=True)
    print('Kiểm tra giọng bằng nhận dạng độc lập…', flush=True)
    audio_sha = hashlib.sha256((out/'narration.wav').read_bytes()).hexdigest()
    review_path, review_key = out/'asr-review.json', out/'asr-audio-sha.txt'
    if review_path.exists() and review_key.exists() and review_key.read_text() == audio_sha:
        review = json.loads(review_path.read_text())
    else:
        review = speech.asr(runtime, timeline, out)
        review_key.write_text(audio_sha)
    save(manifest, render_manifest(root, out))
    verify(root, timeline, review, out, fingerprint)


if __name__ == '__main__':
    root = Path(sys.argv[1]).resolve()
    narration(json.loads((root/'story.json').read_text()), root/'artifacts')
