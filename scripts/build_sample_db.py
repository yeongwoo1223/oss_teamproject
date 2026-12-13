"""공개된 멜로디 샘플들 DB에 저장

각 멜로디는 (MIDI 음표 번호, 박자) 쌍으로 작성
임시 MIDI 파일을 생성하고, build_reference로 다시 읽고 저장
save_database를 src/findmusic/data/sample_db에 저장하여 함께 배포

저장소 루트에서 다음을 실행하세요:
    python scripts/build_sample_db.py
    python scripts/build_sample_db.py --wav listen/

각 멜로디를 WAV 파일로 저장해 귀로 확인 가능합니다!!
"""

import argparse
import tempfile
from pathlib import Path

import pretty_midi
import soundfile as sf

from findmusic import build_reference, load_database, save_database

SECONDS_PER_BEAT = 0.5
OUTPUT = Path(__file__).resolve().parents[1] / "src" / "findmusic" / "data" / "sample_db"

TWINKLE_A = [(60, 1), (60, 1), (67, 1), (67, 1), (69, 1), (69, 1), (67, 2),
             (65, 1), (65, 1), (64, 1), (64, 1), (62, 1), (62, 1), (60, 2)]
TWINKLE_B = [(67, 1), (67, 1), (65, 1), (65, 1), (64, 1), (64, 1), (62, 2)] * 2

FRERE = ([(60, 1), (62, 1), (64, 1), (60, 1)] * 2
         + [(64, 1), (65, 1), (67, 2)] * 2
         + [(67, 0.5), (69, 0.5), (67, 0.5), (65, 0.5), (64, 1), (60, 1)] * 2
         + [(60, 1), (55, 1), (60, 2)] * 2)

ODE_LINE = [(64, 1), (64, 1), (65, 1), (67, 1), (67, 1), (65, 1), (64, 1), (62, 1),
            (60, 1), (60, 1), (62, 1), (64, 1)]

JINGLE_A = [(64, 1), (64, 1), (64, 2), (64, 1), (64, 1), (64, 2),
            (64, 1), (67, 1), (60, 1.5), (62, 0.5), (64, 4)]
JINGLE_B = [(65, 1), (65, 1), (65, 1.5), (65, 0.5), (65, 1), (64, 1), (64, 1), (64, 0.5), (64, 0.5)]

MACDONALD = [(67, 1), (67, 1), (67, 1), (62, 1), (64, 1), (64, 1), (62, 2),
             (71, 1), (71, 1), (69, 1), (69, 1), (67, 3)]

ELISE_A = [(76, 0.5), (75, 0.5), (76, 0.5), (75, 0.5), (76, 0.5), (71, 0.5), (74, 0.5), (72, 0.5), (69, 1.5)]
ELISE_B = [(60, 0.5), (64, 0.5), (69, 0.5), (71, 1.5)]
ELISE_C = [(64, 0.5), (68, 0.5), (71, 0.5), (72, 1.5)]
ELISE_D = [(64, 0.5), (72, 0.5), (71, 0.5), (69, 1.5)]

SONGS = [
    {"id": "twinkle", "title": "Twinkle Twinkle Little Star", "artist": "Traditional",
     "url": "https://en.wikipedia.org/wiki/Twinkle,_Twinkle,_Little_Star",
     "notes": TWINKLE_A + TWINKLE_B + TWINKLE_A},
    {"id": "mary", "title": "Mary Had a Little Lamb", "artist": "Traditional",
     "url": "https://en.wikipedia.org/wiki/Mary_Had_a_Little_Lamb",
     "notes": [(64, 1), (62, 1), (60, 1), (62, 1), (64, 1), (64, 1), (64, 2),
               (62, 1), (62, 1), (62, 2), (64, 1), (67, 1), (67, 2),
               (64, 1), (62, 1), (60, 1), (62, 1), (64, 1), (64, 1), (64, 1), (64, 1),
               (62, 1), (62, 1), (64, 1), (62, 1), (60, 4)]},
    {"id": "london", "title": "London Bridge Is Falling Down", "artist": "Traditional",
     "url": "https://en.wikipedia.org/wiki/London_Bridge_Is_Falling_Down",
     "notes": [(67, 1.5), (69, 0.5), (67, 1), (65, 1), (64, 1), (65, 1), (67, 2),
               (62, 1), (64, 1), (65, 2), (64, 1), (65, 1), (67, 2),
               (67, 1.5), (69, 0.5), (67, 1), (65, 1), (64, 1), (65, 1), (67, 2),
               (62, 2), (67, 2), (64, 1), (60, 3)]},
    {"id": "frere", "title": "Frère Jacques", "artist": "Traditional",
     "url": "https://en.wikipedia.org/wiki/Fr%C3%A8re_Jacques",
     "notes": FRERE},
    {"id": "ode", "title": "Ode to Joy", "artist": "Ludwig van Beethoven",
     "url": "https://en.wikipedia.org/wiki/Ode_to_Joy",
     "notes": ODE_LINE + [(64, 1.5), (62, 0.5), (62, 2)] + ODE_LINE + [(62, 1.5), (60, 0.5), (60, 2)]},
    {"id": "happy_birthday", "title": "Happy Birthday to You", "artist": "Patty Hill, Mildred J. Hill",
     "url": "https://en.wikipedia.org/wiki/Happy_Birthday_to_You",
     "notes": [(67, 0.75), (67, 0.25), (69, 1), (67, 1), (72, 1), (71, 2),
               (67, 0.75), (67, 0.25), (69, 1), (67, 1), (74, 1), (72, 2),
               (67, 0.75), (67, 0.25), (79, 1), (76, 1), (72, 1), (71, 1), (69, 2),
               (77, 0.75), (77, 0.25), (76, 1), (72, 1), (74, 1), (72, 2)]},
    {"id": "jingle_bells", "title": "Jingle Bells", "artist": "James Lord Pierpont",
     "url": "https://en.wikipedia.org/wiki/Jingle_Bells",
     "notes": (JINGLE_A + JINGLE_B + [(64, 1), (62, 1), (62, 1), (64, 1), (62, 2), (67, 2)]
               + JINGLE_A + JINGLE_B + [(67, 1), (67, 1), (65, 1), (62, 1), (60, 4)])},
    {"id": "row_boat", "title": "Row, Row, Row Your Boat", "artist": "Traditional",
     "url": "https://en.wikipedia.org/wiki/Row,_Row,_Row_Your_Boat",
     "notes": [(60, 1.5), (60, 1.5), (60, 1), (62, 0.5), (64, 1.5),
               (64, 1), (62, 0.5), (64, 1), (65, 0.5), (67, 3),
               (72, 0.5), (72, 0.5), (72, 0.5), (67, 0.5), (67, 0.5), (67, 0.5),
               (64, 0.5), (64, 0.5), (64, 0.5), (60, 0.5), (60, 0.5), (60, 0.5),
               (67, 1), (65, 0.5), (64, 1), (62, 0.5), (60, 3)]},
    {"id": "old_macdonald", "title": "Old MacDonald Had a Farm", "artist": "Traditional",
     "url": "https://en.wikipedia.org/wiki/Old_MacDonald_Had_a_Farm",
     "notes": MACDONALD + [(62, 1)] + MACDONALD},
    {"id": "fur_elise", "title": "Für Elise", "artist": "Ludwig van Beethoven",
     "url": "https://en.wikipedia.org/wiki/F%C3%BCr_Elise",
     "notes": ELISE_A + ELISE_B + ELISE_C + [(64, 0.5)] + ELISE_A + ELISE_B + ELISE_D},
    {"id": "nachtmusik", "title": "Eine kleine Nachtmusik", "artist": "Wolfgang Amadeus Mozart",
     "url": "https://en.wikipedia.org/wiki/Eine_kleine_Nachtmusik",
     "notes": [(67, 1), (62, 0.5), (67, 1), (62, 0.5), (67, 0.5), (62, 0.5), (67, 0.5), (71, 0.5), (74, 2),
               (72, 1), (69, 0.5), (72, 1), (69, 0.5), (72, 0.5), (69, 0.5), (66, 0.5), (69, 0.5), (62, 2)]},
]


def write_midi(notes, path):
    """(MIDI 음표, 박자)쌍을 하나의 MIDI파일로"""
    midi = pretty_midi.PrettyMIDI()
    piano = pretty_midi.Instrument(program=0)
    start = 0.0
    for pitch, beats in notes:
        end = start + beats * SECONDS_PER_BEAT
        piano.notes.append(pretty_midi.Note(velocity=100, pitch=pitch, start=start, end=end - 0.02))
        start = end
    midi.instruments.append(piano)
    midi.write(str(path))
    return midi


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--wav", type=Path, help="곡마다 들어 볼 WAV 파일을 저장할 폴더")
    args = parser.parse_args()

    songs = []
    with tempfile.TemporaryDirectory() as tmp:
        for song in SONGS:
            midi_path = Path(tmp) / f"{song['id']}.mid"
            midi = write_midi(song["notes"], midi_path)
            if args.wav:
                args.wav.mkdir(parents=True, exist_ok=True)
                sf.write(args.wav / f"{song['id']}.wav", 0.3 * midi.synthesize(fs=16000), 16000)
            songs.append({
                "id": song["id"],
                "title": song["title"],
                "artist": song["artist"],
                "url": song["url"],
                "melody": build_reference(midi_path),
            })

    save_database(songs, OUTPUT)
    for song in load_database(OUTPUT):
        print(f"{song['id']:15s} {len(song['melody']):4d} frames")
    print(f"saved {len(songs)} songs to {OUTPUT}")


if __name__ == "__main__":
    main()