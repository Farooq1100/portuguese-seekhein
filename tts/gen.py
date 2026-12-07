import asyncio, json, os, re, unicodedata
import edge_tts

VOICES = {"m": "pt-PT-DuarteNeural", "f": "pt-PT-RaquelNeural"}

def slug(t):
    t = unicodedata.normalize("NFD", t.lower())
    t = "".join(c for c in t if unicodedata.category(c) != "Mn")
    t = re.sub(r"[^a-z0-9]+", "-", t).strip("-")
    return t or "x"

async def main():
    texts = [l.strip() for l in open("texts.txt", encoding="utf-8") if l.strip()]
    done = []
    for t in texts:
        s = slug(t)
        say = t.replace("Farooq", "Faruk")
        ok = True
        for g, v in VOICES.items():
            os.makedirs(f"audio/{g}", exist_ok=True)
            path = f"audio/{g}/{s}.mp3"
            if os.path.exists(path):
                continue
            for attempt in range(3):
                try:
                    await edge_tts.Communicate(say, v).save(path)
                    break
                except Exception as e:
                    print("retry", t, g, e)
                    await asyncio.sleep(3)
            else:
                ok = False
        if ok:
            done.append(s)
    json.dump(sorted(set(done)), open("audio/index.json", "w"))
    print(len(done), "texts ready")

asyncio.run(main())
