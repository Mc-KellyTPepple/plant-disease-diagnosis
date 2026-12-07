"""Pick 12 random photos from the PlantDoc test split (fixed seed), run the deployed model, and write quiz/quiz.json plus
small JPEGs. Nothing is edited by hand. Usage: python make_quiz.py plantdoc/test"""
import json, os, random, sys
from PIL import Image
import classifier as c
from disease_info import DISEASE_INFO
from evaluate_plantdoc import FOLDER_TO_LABEL

SEED, N = 2026, 12
root = sys.argv[1]
idx = {v: k for k, v in c.LABELS.items()}
files = []
for folder in sorted(os.listdir(root)):
    if folder in FOLDER_TO_LABEL:
        for fn in sorted(os.listdir(os.path.join(root, folder))):
            files.append((folder, fn))
rng = random.Random(SEED)
rng.shuffle(files)
name = lambda i: DISEASE_INFO.get(c.LABELS[i], {}).get("name", c.LABELS[i])
os.makedirs("quiz/img", exist_ok=True)
items = []
for folder, fn in files:
    if len(items) == N:
        break
    try:
        img = Image.open(os.path.join(root, folder, fn)); img.load(); img = img.convert("RGB")
    except Exception:
        continue
    probs = c.probabilities(img)
    truth = idx[FOLDER_TO_LABEL[folder]]
    order = [int(i) for i in probs.argsort()[::-1]]
    a = c.assess(probs)
    k = len(items)
    wrong = [i for i in order if i != truth][:3]
    opts = [truth] + wrong
    random.Random(SEED + k).shuffle(opts)
    sc = 520 / max(img.size)
    img.resize((round(img.width * sc), round(img.height * sc)), Image.LANCZOS).save(f"quiz/img/l{k+1}.jpg", quality=80)
    items.append({"img": f"l{k+1}.jpg", "truth": name(truth), "options": [name(o) for o in opts], "level": a["level"],
                  "top": [{"name": name(o), "p": round(float(probs[o]), 3)} for o in order[:3]], "modelRight": order[0] == truth,
                  "inTop3": truth in order[:3], "source": folder})
json.dump({"seed": SEED, "n": N, "items": items}, open("quiz/quiz.json", "w"), indent=1)
print(json.dumps({"right": sum(i["modelRight"] for i in items), "levels": [i["level"] for i in items]}))
