# drive the real program in a pseudo console, as a double-click would
import os, re, subprocess, sys, time, shutil, json
from winpty import PtyProcess
from PIL import Image, ImageGrab
from cryptography.hazmat.primitives.asymmetric import rsa
from cryptography.hazmat.primitives import serialization as s
d = os.path.abspath("run"); os.makedirs(d)
src = os.path.exists("desktop-tool") and not os.path.exists("autofill-brave.exe")
if not src: shutil.copy("autofill-brave.exe", d)
Image.new("RGB", (816, 1110), "red").save(d + "/card.png")
key = rsa.generate_private_key(65537, 2048).private_bytes(s.Encoding.PEM, s.PrivateFormat.PKCS8, s.NoEncryption()).decode()
json.dump({"type": "service_account", "project_id": "x", "private_key_id": "x", "private_key": key, "client_email": "x@x.iam.gserviceaccount.com", "client_id": "1", "token_uri": "https://oauth2.googleapis.com/token"}, open(d + "/client_secrets.json", "w"))
def xml(name, card):
    open(f"{d}/{name}", "w").write(f"<order><details><quantity>1</quantity><bracket>18</bracket><stock>(S33) Superior Smooth</stock><foil>false</foil></details><fronts>{card}</fronts><cardback>{d}\\card.png</cardback></order>")
xml("cards.xml", f"<card><id>{d}\\card.png</id><slots>0</slots><name>card.png</name></card>")
if sys.argv[1] == "drive": xml("cards.xml", "<card><id>1dExUXwkN94YAr-U_asBdEAu4mpRjKM3o</id><slots>0</slots></card>")
else: xml("stardew.xml", f"<card><id>{d}\\card.png</id><slots>0</slots><name>card.png</name></card>")
brave = os.path.exists(r"C:\Program Files\BraveSoftware\Brave-Browser\Application\brave.exe")
print("BRAVE", brave)
cmd = f'"{sys.executable}" "{os.path.abspath("desktop-tool/autofill.py")}"' if src else d + "\\autofill-brave.exe"
p = PtyProcess.spawn(cmd, cwd=d, dimensions=(50, 160))
out = []
import threading
def rd():
    while True:
        try: out.append(p.read(4096))
        except EOFError: break
threading.Thread(target=rd, daemon=True).start()
keys = 0; t = time.time(); last = 0
while time.time() - t < 150 and p.isalive():
    time.sleep(3); text = "".join(out)
    if len(text) == last and keys < 16:
        if "Multiple XML files" in text and not globals().get("picked"):
            p.write(" "); time.sleep(1); picked = True
        if keys == 0 and not brave: p.write("chrome")
        p.write("\r"); keys += 1
    last = len(text)
try: ImageGrab.grab().save("screen.png")
except Exception as e: print(e)
text = re.sub(r"\x1b\[[0-9;?]*[A-Za-z]|\x1b\][^\x07]*\x07|\x1b[=>]", "", "".join(out))
print("ALIVE", p.isalive(), "KEYS", keys); print(text[-9000:].encode("ascii", "replace").decode())
if os.path.exists(d + "/autofill_crash_log.txt"): print("CRASH LOG", open(d + "/autofill_crash_log.txt", encoding="utf8").read()[-3000:])
