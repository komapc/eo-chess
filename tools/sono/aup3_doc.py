"""Печатает XML-структуру проекта Audacity (.aup3) из бинарного представления (ProjectSerializer)."""
import sqlite3, struct, sys

def parse(dict_blob, doc_blob):
    names, out, st = {}, [], {"cs": 1}
    def walk(b, sink):
        i, cs = 0, st["cs"]
        while i < len(b):
            t = b[i]; i += 1
            if t == 0:   # CharSize
                cs = b[i]; i += 1; st["cs"] = cs
            elif t == 15:  # Name
                nid, ln = struct.unpack_from("<HH", b, i); i += 4
                raw = b[i:i + ln]; i += ln
                names[nid] = raw.decode("utf-16-le" if cs == 2 else "utf-32-le" if cs == 4 else "utf-8")
            elif t == 1:
                (nid,) = struct.unpack_from("<H", b, i); i += 2; sink.append(("start", names.get(nid, nid)))
            elif t == 2:
                (nid,) = struct.unpack_from("<H", b, i); i += 2; sink.append(("end", names.get(nid, nid)))
            elif t == 3:
                nid, ln = struct.unpack_from("<Hi", b, i); i += 6
                raw = b[i:i + ln]; i += ln
                sink.append(("attr", names.get(nid, nid), raw.decode("utf-16-le" if cs == 2 else "utf-32-le" if cs == 4 else "utf-8", "replace")))
            elif t in (4, 6):
                nid, v = struct.unpack_from("<Hi", b, i); i += 6; sink.append(("attr", names.get(nid, nid), v))
            elif t == 5:
                nid, v = struct.unpack_from("<HB", b, i); i += 3; sink.append(("attr", names.get(nid, nid), bool(v)))
            elif t == 7:
                nid, v = struct.unpack_from("<Hq", b, i); i += 10; sink.append(("attr", names.get(nid, nid), v))
            elif t == 8:
                nid, v = struct.unpack_from("<HI", b, i); i += 6; sink.append(("attr", names.get(nid, nid), v))
            elif t == 9:
                nid, v, dg = struct.unpack_from("<Hfi", b, i); i += 10; sink.append(("attr", names.get(nid, nid), v))
            elif t == 10:
                nid, v, dg = struct.unpack_from("<Hdi", b, i); i += 14; sink.append(("attr", names.get(nid, nid), v))
            elif t in (11, 12):
                (ln,) = struct.unpack_from("<i", b, i); i += 4; i += ln
            elif t in (13, 14):
                pass
            elif t == 16:  # Audacity 4 (.aup4): двоичный атрибут (напр. миниатюра PNG)
                nid, ln = struct.unpack_from("<Hi", b, i); i += 6 + ln
            else:
                raise ValueError(f"tipo {t} ĉe {i - 1}")
    walk(dict_blob, [])
    walk(doc_blob, out)
    return out

if __name__ == "__main__":
    con = sqlite3.connect(sys.argv[1])
    d, doc = con.execute("select dict, doc from project where id=1").fetchone()
    depth = 0
    for ev in parse(d, doc):
        if ev[0] == "start":
            print("  " * depth + "<" + str(ev[1])); depth += 1
        elif ev[0] == "end":
            depth -= 1
        else:
            print("  " * depth + f"  {ev[1]}={ev[2]!r}")
