"""Switch agent mid-chat (Claude → Codex → Claude in one chat, with a hand-over brief), and Claude handing one task to
Codex. Real turns (needs `claude` and `codex` logged in).
  ~/.remotecc/venv/bin/python -I bridge/tests/switch.py"""
import os, pathlib, secrets, shutil, subprocess, sys, time
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from harness import Bridge, check, done

PROJ = pathlib.Path(f"/tmp/remotecc-sw-{secrets.token_hex(3)}").resolve(); PROJ.mkdir()
subprocess.run(["git", "init", "-q", str(PROJ)])
import atexit
atexit.register(lambda: shutil.rmtree(PROJ, ignore_errors=True))

b = Bridge(7806, "switch")
a = b.pair("Switch phone")
WORD = "kiwi" + secrets.token_hex(2)
TO = os.environ.get("SWITCH_TO", "codex")   # SWITCH_TO=agy when Codex is out of quota
NAME = {"codex": "Codex", "agy": "agy"}[TO]


def turn(text, sid="", profile="claude-yolo", t=400, **f):
    rid = secrets.token_hex(8)
    a.queue(rid, text, sid=sid, cwd=str(PROJ), profile=profile, **f)
    st, d = a.wait(rid, t=t)
    g = lambda k: d.get(k, {}).get("stringValue", "")
    return st, g("reply"), g("resultSessionId"), g("error")


def session(sid):
    for _ in range(30):
        doc = a.doc(f"clo/local/terminalSessions/{sid}")
        if doc:
            return {k: (v.get("stringValue") if isinstance(v, dict) and "stringValue" in v else v) for k, v in doc.items()}
        time.sleep(1)
    return {}


st, r1, s1, err = turn(f"Create a file notes.txt here containing the word {WORD}. Then reply with exactly: ok", model="haiku")
check("Claude turn: file made", st == "done" and s1 and (PROJ / "notes.txt").exists(), (st, err, r1[-200:]))

st, r2, s2, err = turn(f"Which secret word is in notes.txt, and which agent created that file? Answer in one short line.", sid=s1, switchTo=TO)
print("   codex reply:", r2[-300:])
check(f"switch to {NAME}: a new session, not the Claude one", st == "done" and s2 and s2 != s1, (st, err))
check(f"…{NAME} knew the context (the word)", WORD in r2, r2[-300:])
d2 = session(s2)
check("…new session is a Codex session continuing the Claude one", d2.get("agent") == TO and d2.get("continuedFrom") == s1,
      {k: d2.get(k) for k in ("agent", "continuedFrom", "title")})
tr = str(d2.get("transcript"))
check("…the chat shows what was typed, not the hand-over brief", "Bàn giao" not in tr and "Which secret word" in tr, tr[:300])
check("…the chat keeps its name", "[Bàn giao" not in (d2.get("title") or ""), d2.get("title"))

st, r3, s3, err = turn(f"Switching back: in one short line, what did {NAME} just answer?", sid=s2, switchTo="claude", model="haiku")
print("   claude reply:", r3[-300:])
d3 = session(s3)
check("switch back to Claude: new Claude session after the Codex one", st == "done" and s3 not in (s1, s2) and d3.get("continuedFrom") == s2,
      (st, err, d3.get("continuedFrom")))
check(f"…Claude knew what {NAME} said", WORD in r3, r3[-300:])

st, r4, _, err = turn(f"Giao cho {NAME}: ask it to reply with exactly the word pong. Then tell me what it answered.", sid=s3, model="haiku")
print("   delegate reply:", r4[-400:])
check("Claude hands one task to Codex and reports its answer", st == "done" and "pong" in r4.lower() and NAME.lower() in r4.lower() and "hạn mức" not in r4 and "limit" not in r4.lower(), r4[-400:])

b.stop()
done()
