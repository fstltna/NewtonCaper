#!/usr/bin/env python3
"""Puts src/ together as NewtonCaper.ns (Unix line ends) and NewtonCaper.f (Mac line ends, for NTK)."""
import os
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
t = ''.join(open(root + '/src/%s.ns' % f).read().rstrip('\n') + '\n\n' for f in 'views tiles sounds base1 base2'.split())
assert t.isascii() and '\r' not in t and '\t' not in t
open(root + '/NewtonCaper.ns', 'w').write(t); open(root + '/NewtonCaper.f', 'w', newline='').write(t.replace('\n', '\r'))
print('NewtonCaper.ns', len(t), 'bytes')
