
import csv, os, sys
IN_CSV  = "output/austin_garage_door_raw.csv"
OUT_CSV = "output/austin_garage_door_leads.csv"

def lemon_score(row):
    score = 0
    if not row.get("website"): score += 5
    if not row.get("claimed") or row["claimed"] == "False": score += 10
    if not row.get("rating") or float(row["rating"]) < 4.0: score += 5
    if not row.get("review_count") or int(row["review_count"].split()[0]) < 5: score += 5
    return min(score, 25)

def main():
    with open(IN_CSV, newline='', encoding='utf-8') as f_in, \
         open(OUT_CSV, 'w', newline='', encoding='utf-8') as f_out:
        reader = csv.DictReader(f_in)
        writer = csv.DictWriter(f_out, fieldnames=reader.fieldnames+["lemon_score"])
        writer.writeheader()
        for row in reader:
            row["lemon_score"] = lemon_score(row)
            writer.writerow(row)
    print("cleaned ->", OUT_CSV)
if __name__ == "__main__":
    main()
