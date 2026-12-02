import os
# Fetches the three single-page sources the loaders read from the cache.
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fetchlib import *
fetch("https://www.aims-worldrunning.org/countries/51.html", S+"/raw/misc", key="aims_jp", force=True)
fetch("https://rundida.com/ja/marathon/japan/", S+"/raw/misc", key="rundida_jp", force=True)
fetch("https://trailrunner.jp/taikai.html", S+"/raw/misc/trail", key="taikai", force=True)
print("ok")
