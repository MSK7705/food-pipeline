"""Pick a food photo -> print nutrition. Run: python run_photo.py"""
import os
from getpass import getpass
import subprocess
from PIL import Image

if not os.environ.get("GOOGLE_API_KEY"):
    os.environ["GOOGLE_API_KEY"] = getpass("Gemini API key (blank = CV only): ").strip()

from pipeline import FoodPipeline  # after the key is set, so Gemini sees it

print("Loading models...")
pipe = FoodPipeline()

while True:
    # macOS native file picker (no tkinter needed); Cancel -> empty path
    path = subprocess.run(["osascript", "-e", 'POSIX path of (choose file of type {"public.image"} with prompt "Pick a food photo (Cancel = quit)")'],
                          capture_output=True, text=True).stdout.strip()
    if not path:
        break
    r = pipe.run(Image.open(path).convert("RGB"))
    vlm = hasattr(r, "refinement_status")  # Gemini-refined result has a different shape
    print(f"\n{os.path.basename(path)}  ({r.processing_time_ms} ms, {'checked by Gemini' if vlm else 'CV only'})")
    if not r.items:
        print("No food detected.")
        continue
    print(f"{'Food':<22}{'grams':>7}{'kcal':>8}{'protein':>9}{'fat':>7}{'carbs':>7}{'fiber':>7}  confidence")
    for i in r.items:
        food, grams, conf = (i.refined.display_name, i.portion.estimated_grams, i.refined.vlm_confidence) if vlm \
            else (i.display_name, i.estimated_grams, i.classification_confidence)
        n = i.nutrition_total
        print(f"{food:<22}{grams:>7.0f}{n.calories_kcal:>8.0f}{n.protein_g:>9.1f}{n.fat_g:>7.1f}{n.carbs_g:>7.1f}{n.fiber_g:>7.1f}  {conf:.0%}")
    t = r.totals
    print(f"{'TOTAL':<22}{'':>7}{t.calories_kcal:>8.0f}{t.protein_g:>9.1f}{t.fat_g:>7.1f}{t.carbs_g:>7.1f}{t.fiber_g:>7.1f}")
    notes = r.notes if vlm else r.warnings
    if notes:
        print("Notes:", notes)
