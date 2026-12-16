#!/usr/bin/env python3
"""Print the next request (requests/*.json) whose "topic" is not in topics_done.txt. Prints nothing when the queue is empty."""
import glob, json, os
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
p = os.path.join(root, 'topics_done.txt')
done = {l.strip() for l in open(p, encoding='utf-8') if l.strip()} if os.path.exists(p) else set()
for f in sorted(glob.glob(os.path.join(root, 'requests', '*.json'))):
    try: topic = json.load(open(f, encoding='utf-8')).get('topic', '').strip()
    except Exception: continue
    if topic and topic not in done:
        print(os.path.relpath(f, root)); break
