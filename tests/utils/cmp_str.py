from difflib import SequenceMatcher, unified_diff

def get_opcodes(a,b,s):
    for tag, i1, i2, j1, j2 in s.get_opcodes():
        print('{:7}   a[{}:{}] --> b[{}:{}] {!r:>8} --> {!r}'.format(
            tag, i1, i2, j1, j2, a[i1:i2], b[j1:j2]))


def cmp_str(a:str,b:str,fromfile,tofile) -> bool:
    a_lines = a.splitlines(True)
    b_lines = b.splitlines(True)

    comparator = SequenceMatcher(lambda x: x in (" ","\t","\n","\000"),a=a_lines,b=b_lines)
    cmp_ratio = comparator.quick_ratio()
    if cmp_ratio != 1.0:
        print(f"string compare ratio: {cmp_ratio}")

        get_opcodes(a,b,comparator)

        print("".join(unified_diff(a_lines,b_lines,fromfile,tofile)))
        return False
    else:
        return True