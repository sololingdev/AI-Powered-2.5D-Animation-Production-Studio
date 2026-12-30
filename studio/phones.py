import json,sys
from piper_tts import PiperVoice
v=PiperVoice.load(sys.argv[1])
print(json.dumps([[v.phonemes_to_ids(x) for x in v.phonemize(t)] for t in json.loads(sys.stdin.buffer.read().decode('utf8'))]))
