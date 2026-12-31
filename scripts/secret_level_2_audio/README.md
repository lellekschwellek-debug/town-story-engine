Working scripts for the acted voice ("Gefühl-Stimme 3") and the real music of The Secret LEVEL part 2. Paths point at the
session's scratch folder: adjust before reuse.
- Voice: Chatterbox (MIT), files from huggingface.co/onnx-community/chatterbox-ONNX (q4 language model), reference `voice3_reference.wav`
  (made with Kokoro am_fenrir). `plan3.py` = feeling per sentence, `rec.py` = several takes, `fit3.py` = best take placed on the picture timing.
- Music (CC0, Komiku, Free Music Archive via huggingface.co/datasets/Lucasgitguy-co/FMA-CC0-Text-to-Music): 145632 Fight, run, breath deeply;
  140390 Le Grand Village; 145630 Remember this shadow; 145631 Tension; 155175 The Ultimate Threat.
- Mix: `SFX_DUCK=0.62 MUSIC_DB=18 python audio_tools/mix.py 165.31`
