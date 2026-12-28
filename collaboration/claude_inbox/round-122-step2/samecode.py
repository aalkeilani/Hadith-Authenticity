import sys
a = open(sys.argv[1], encoding='utf-8').read(); b = open(sys.argv[2], encoding='utf-8').read()
q = chr(34) * 3
ia = a.index(q, 3); ib = b.index(q, 3)
print('code identical after docstring:', a[ia:] == b[ib:])
