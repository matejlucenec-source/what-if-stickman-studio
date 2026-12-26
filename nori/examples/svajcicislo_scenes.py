#!/usr/bin/env python3
"""Nori Short svajcicislo (Naucime sa), scenes in examples/svajcishorts.py   python3 examples/svajcicislo_scenes.py sk"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from svajcishorts import main
main("svajcicislo", sys.argv[1] if len(sys.argv) > 1 else "sk")
