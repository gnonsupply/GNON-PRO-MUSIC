import glob, zipfile, wave, io, collections, array
import mido
ok = True
def chk(c, m):
    global ok
    print(('PASS ' if c else 'FAIL ') + m); ok = ok and c
for f in sorted(g for g in glob.glob('out/*.mid') if 'melodia' not in g):
    mid = mido.MidiFile(f)
    name = f.split('/')[-1][:-4]
    tempo = [m.tempo for t in mid.tracks for m in t if m.type == 'set_tempo'][0]
    notes = collections.defaultdict(list)
    for t in mid.tracks:
        for m in t:
            if m.type == 'note_on' and m.velocity > 0: notes[m.channel].append(m.note)
    names = [m.name for t in mid.tracks for m in t if m.type == 'track_name']
    print(name, 'bpm', round(60000000 / tempo), 'faixas', names, 'notas por canal', {c: len(v) for c, v in notes.items()}, 'duração', round(mid.length, 1), 's')
    chk(len(mid.tracks) == 4 and 9 in notes and 1 in notes and 2 in notes, name + ': MIDI válido com bateria, baixo e acordes')
    on = sum(1 for t in mid.tracks for m in t if m.type == 'note_on' and m.velocity > 0)
    off = sum(1 for t in mid.tracks for m in t if m.type == 'note_off' or (m.type == 'note_on' and m.velocity == 0))
    chk(on == off, name + f': todas as notas fecham ({on}/{off})')
for z in sorted(glob.glob('out/*.zip')):
    zf = zipfile.ZipFile(z)
    chk(zf.testzip() is None, z.split('/')[-1] + ': ZIP íntegro (CRC ok)')
    names = zf.namelist()
    chk(set(names) == {'instrumental_mix.wav', 'peca_bateria.wav', 'peca_baixo.wav', 'peca_acordes.wav', 'instrumental.mid', 'LEIA-ME.txt'}, '  arquivos: ' + ', '.join(names))
    durs = {}
    for n in names:
        if n.endswith('.wav'):
            w = wave.open(io.BytesIO(zf.read(n)))
            a = array.array('h'); a.frombytes(w.readframes(w.getnframes()))
            durs[n] = (round(w.getnframes() / w.getframerate(), 2), round(max(abs(x) for x in a) / 32768, 2))
    print('  WAVs (duração s, pico):', durs)
    d0 = list(durs.values())[0][0]
    chk(all(abs(v[0] - d0) < 0.01 for v in durs.values()), '  todas as peças têm a mesma duração')
    chk(all(v[1] > 0.05 for v in durs.values()), '  nenhuma peça está muda')
    mm = mido.MidiFile(file=io.BytesIO(zf.read('instrumental.mid')))
    chk(abs(mm.length - d0) < 0.35, f'  MIDI ({mm.length:.2f}s) casa com o WAV ({d0}s)')
    print('  leia-me:', zf.read('LEIA-ME.txt').decode('utf-8').splitlines()[2:5])
# MIDI vindo do áudio (melodia de teste: Dó4 Mi4 Sol4 Lá4 Sol4)
for f in sorted(glob.glob('out/*melodia*.mid')):
    mid = mido.MidiFile(f)
    seq = [m.note for t in mid.tracks for m in t if m.type == 'note_on' and m.velocity > 0]
    off = [m.note for t in mid.tracks for m in t if m.type == 'note_off' or (m.type == 'note_on' and m.velocity == 0)]
    tempo = [m.tempo for t in mid.tracks for m in t if m.type == 'set_tempo']
    chk(seq == [60, 64, 67, 69, 67] and len(off) == 5, f.split('/')[-1] + ': notas ' + str(seq) + ', tempo ' + str(round(60000000 / tempo[0])) + ' BPM, duração ' + str(round(mid.length, 2)) + ' s')
print('TUDO OK' if ok else 'HOUVE FALHA')
