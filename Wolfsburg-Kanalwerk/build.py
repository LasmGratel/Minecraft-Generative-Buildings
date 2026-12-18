
"""Generate the single Wolfsburg structure template."""
import sys
import json
from pathlib import Path
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here/'work'/'lib'))
import numpy as np
from engine import World
from kanalwerk import build
if __name__=='__main__':
    w=World()
    build(w)
    if w.issues:
        print(json.dumps(dict(w.issues),indent=2))
        raise SystemExit(1)
    report=w.export(here/'volkswagen_wolfsburg.nbt')
    print(json.dumps(report,ensure_ascii=False,indent=2))
    (here/'work'/'report.json').write_text(json.dumps(report,indent=2),encoding='utf8')
    np.save(here/'work'/'grid.npy',w.grid)
    (here/'work'/'palette.json').write_text(json.dumps(w.palette),encoding='utf8')
