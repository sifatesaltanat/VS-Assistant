import sqlite3
import json
from pathlib import Path

DB_PATH = Path("database/viridiscan.db")
conn = sqlite3.connect(DB_PATH)
cursor = conn.cursor()

# ---------- PLANTS ----------
plants = {
    1: "Apple",
    2: "Cherry",
    3: "Corn",
    4: "Grape",
    5: "Orange",
    6: "Peach",
    7: "Pepper Bell",
    8: "Potato",
    9: "Rice",
    10: "Squash",
    11: "Strawberry",
    12: "Tomato",
    13: "Wheat",
}

for pid, name in plants.items():
    cursor.execute(
        "INSERT OR IGNORE INTO plants (id, name, icon) VALUES (?, ?, ?)",
        (pid, name, name.lower().replace(" ", "_"))
    )

# ---------- DISEASES ----------
disease_ids = {}

def add_disease(plant_id, key, name, symptoms, treatment):
    cursor.execute("""
        INSERT INTO diseases (plant_id, name, symptoms, treatment)
        VALUES (?, ?, ?, ?)
    """, (plant_id, name, json.dumps(symptoms), json.dumps(treatment)))
    disease_ids[key] = cursor.lastrowid


# ================= APPLE =================
add_disease(1,"Apple_Scab","Apple Scab",
["Olive green spots","Leaf curling","Fruit lesions"],
["Prune infected leaves","Improve air circulation"])

add_disease(1,"Apple_Black_Rot","Black Rot",
["Purple spots","Black shriveled fruit","Cankers on bark"],
["Remove infected fruit","Apply fungicide","Prune dead wood"])

add_disease(1,"Apple_Cedar_Rust","Cedar Apple Rust",
["Yellow-orange leaf spots","Orange jelly-like galls"],
["Early season fungicide","Remove nearby juniper trees"])

# ================= CHERRY =================
add_disease(2,"Cherry_Powdery_Mildew","Powdery Mildew",
["White powdery patches","Curled leaves"],
["Increase sunlight exposure","Apply sulfur-based fungicide"])

# ================= CORN =================
add_disease(3,"Corn_Cercospora_Leaf_Spot","Gray Leaf Spot",
["Rectangular gray lesions","Leaf blighting"],
["Crop rotation","Resistant hybrids"])

add_disease(3,"Corn_Common_Rust","Common Rust",
["Brown pustules","Leaf yellowing"],
["Use resistant hybrids","Early planting"])

add_disease(3,"Corn_Northern_Leaf_Blight","Northern Leaf Blight",
["Cigar-shaped lesions","Tan spots"],
["Crop rotation","Fungicide if severe"])

# ================= GRAPE =================
add_disease(4,"Grape_Black_Rot","Black Rot",
["Small brown leaf spots","Shriveled black berries"],
["Remove mummified berries","Fungicide spray"])

add_disease(4,"Grape_Esca","Esca (Black Measles)",
["Interveinal stripes","Fruit spotting"],
["Protect pruning wounds","Remove dead vines"])

add_disease(4,"Grape_Leaf_Blight","Leaf Blight",
["Irregular red-brown lesions","Premature leaf drop"],
["Improve canopy airflow","Copper-based sprays"])

# ================= ORANGE =================
add_disease(5,"Orange_Citrus_Greening","Citrus Greening (HLB)",
["Mottled yellow leaves","Small bitter lopsided fruit"],
["Control psyllid insects","Remove infected trees"])

# ================= PEACH =================
add_disease(6,"Peach_Bacterial_Spot","Bacterial Spot",
["Small water-soaked spots","Shot-hole appearance"],
["Avoid high nitrogen","Apply copper sprays"])

# ================= PEPPER =================
add_disease(7,"Pepper_Bell_Bacterial_Spot","Bacterial Spot",
["Small dark lesions","Leaf drop"],
["Use pathogen-free seeds","Avoid overhead watering"])

# ================= POTATO =================
add_disease(8,"Potato_Early_Blight","Early Blight",
["Concentric rings","Lower leaf yellowing"],
["Remove debris","Avoid overhead irrigation"])

add_disease(8,"Potato_Late_Blight","Late Blight",
["Water-soaked lesions","White mold under leaves"],
["Destroy infected plants","Proper hilling"])

# ================= RICE =================
add_disease(9,"Rice_Brown_Spot","Brown Spot",
["Oval brown spots","Gray centers"],
["Improve soil nutrition","Use certified seeds"])

add_disease(9,"Rice_Hispa","Rice Hispa",
["White leaf streaks","Scraping of green tissue"],
["Manual collection","Controlled insecticide"])

add_disease(9,"Rice_Leaf_Blast","Leaf Blast",
["Spindle-shaped lesions","Leaf drying"],
["Balanced nitrogen fertilizer","Systemic fungicide"])

# ================= SQUASH =================
add_disease(10,"Squash_Powdery_Mildew","Powdery Mildew",
["White dust-like coating","Premature leaf death"],
["Increase air circulation","Apply horticultural oils"])

# ================= STRAWBERRY =================
add_disease(11,"Strawberry_Leaf_Scorch","Leaf Scorch",
["Purplish spots","Dried leaf margins"],
["Remove older leaves","Maintain plant vigor"])

# ================= TOMATO =================
add_disease(12,"Tomato_Bacterial_Spot","Bacterial Spot",
["Dark greasy spots","Fruit blemishes"],
["Avoid overhead irrigation","Crop rotation"])

add_disease(12,"Tomato_Early_Blight","Early Blight",
["Target rings","Yellowing leaves"],
["Staking for airflow","Remove bottom leaves"])

add_disease(12,"Tomato_Late_Blight","Late Blight",
["Greasy dark lesions","White mold"],
["Destroy infected plants immediately"])

add_disease(12,"Tomato_Leaf_Mold","Leaf Mold",
["Yellow spots on top","Olive mold below"],
["Reduce humidity","Increase ventilation"])

add_disease(12,"Tomato_Septoria_Leaf_Spot","Septoria Leaf Spot",
["Small circular spots","Dark borders"],
["Mulch the soil","Avoid wetting leaves"])

add_disease(12,"Tomato_Spider_Mites","Spider Mites",
["Yellow stippling","Fine webbing"],
["Increase humidity","Apply miticides"])

add_disease(12,"Tomato_Target_Spot","Target Spot",
["Large concentric lesions","Stem pits"],
["Improve drainage","Apply fungicide"])

add_disease(12,"Tomato_Mosaic_Virus","Tomato Mosaic Virus",
["Mottled green/yellow leaves","Stunted growth"],
["Sanitize tools","Control aphids"])

add_disease(12,"Tomato_Yellow_Leaf_Curl_Virus","Yellow Leaf Curl Virus",
["Upward leaf curling","Yellow margins"],
["Control whiteflies","Use row covers"])

# ================= WHEAT =================
add_disease(13,"Wheat_Brown_Rust","Brown Rust",
["Randomly scattered orange pustules"],
["Early fungicide spray","Resistant cultivars"])

add_disease(13,"Wheat_Yellow_Rust","Yellow Rust",
["Yellow stripes along veins"],
["Use resistant varieties","Cold weather monitoring"])


# ---------- MEDICINES ----------
disease_medicines = {
    "Apple_Scab": [("Score 250 EC","Difenoconazole","Fungicide","0.5 ml/L","Foliar spray at pink bud stage","14 days")],
    "Apple_Black_Rot": [("Flint 50 WG","Trifloxystrobin","Fungicide","0.15 g/L","Foliar spray during fruit development","14 days")],
    "Apple_Cedar_Rust": [("Rally 40W","Myclobutanil","Fungicide","0.4 g/L","Foliar spray every 7–10 days","14 days")],
    "Cherry_Powdery_Mildew": [("Kumulus DF","Sulphur","Fungicide","3 g/L","Foliar spray upon first sign","3 days")],
    "Corn_Cercospora_Leaf_Spot": [("Headline SC","Pyraclostrobin","Fungicide","1.2 ml/L","Foliar spray at tasseling","21 days")],
    "Corn_Common_Rust": [("Amistar","Azoxystrobin","Fungicide","1 ml/L","Foliar spray","14 days")],
    "Corn_Northern_Leaf_Blight": [("Aproach Prima","Picoxystrobin + Cyproconazole","Fungicide","0.8 ml/L","Foliar spray at VT/R1 stage","21 days")],
    "Grape_Black_Rot": [("Topas 100 EC","Penconazole","Fungicide","0.5 ml/L","Foliar spray pre-bloom","28 days")],
    "Grape_Esca": [("VitiSeal","Tea tree oil + Sealant","Wound Protectant","Ready to use","Paint on pruning wounds","N/A")],
    "Grape_Leaf_Blight": [("Bordeaux Mixture","Copper Sulphate + Lime","Fungicide","10 g/L (1%)","Foliar spray in rainy season","15 days")],
    "Orange_Citrus_Greening": [("Admire 200 SL","Imidacloprid","Insecticide","0.5 ml/L","Soil drench for Asian Citrus Psyllid","30 days")],
    "Peach_Bacterial_Spot": [("Kocide 3000","Copper Hydroxide","Bactericide","2 g/L","Foliar spray at dormant/bloom","7 days")],
    "Pepper_Bell_Bacterial_Spot": [("Nordox 75 WG","Cuprous Oxide","Bactericide","1.5 g/L","Foliar spray every 7 days","7 days")],
    "Potato_Early_Blight": [("Indofil M-45","Mancozeb","Fungicide","2.5 g/L","Foliar spray","7 days")],
    "Potato_Late_Blight": [("Ridomil Gold MZ 68","Metalaxyl-M + Mancozeb","Fungicide","2.5 g/L","Preventative foliar spray","7 days")],
    "Rice_Brown_Spot": [("Nativo 75 WG","Tebuconazole + Trifloxystrobin","Fungicide","0.4 g/L","Foliar spray at boot stage","21 days")],
    "Rice_Hispa": [("Katyayani MAL50","Malathion 50% EC","Insecticide","2 ml/L","Foliar spray at pest appearance","14 days")],
    "Rice_Leaf_Blast": [("Beam 75 WP","Tricyclazole","Fungicide","0.6 g/L","Foliar spray at nursery or boot stage","30 days")],
    "Squash_Powdery_Mildew": [("Procure 480 SC","Triflumizole","Fungicide","0.4 ml/L","Foliar spray at first sign","0 days")],
    "Strawberry_Leaf_Scorch": [("Topsin-M 70 WP","Thiophanate-methyl","Fungicide","1 g/L","Foliar spray before bloom","1 day")],
    "Tomato_Bacterial_Spot": [("Agrimycin-100","Streptomycin Sulfate","Bactericide","1 g/4 L","Foliar spray","7 days")],
    "Tomato_Early_Blight": [("Dithane M-45","Mancozeb","Fungicide","2 g/L","Foliar spray","7 days")],
    "Tomato_Late_Blight": [("Revus Top","Mandipropamid + Difenoconazole","Fungicide","0.5 ml/L","Foliar spray","1 day")],
    "Tomato_Leaf_Mold": [("Scala SC","Pyrimethanil","Fungicide","1.5 ml/L","Greenhouse/Field spray","7 days")],
    "Tomato_Septoria_Leaf_Spot": [("Echo 720","Chlorothalonil","Fungicide","2.5 ml/L","Foliar spray","7 days")],
    "Tomato_Spider_Mites": [("Abamectin 1.8% EC","Abamectin","Acaricide","0.5 ml/L","Spray on undersides of leaves","7 days")],
    "Tomato_Target_Spot": [("Tanos 50 WG","Famoxadone + Cymoxanil","Fungicide","0.6 g/L","Foliar spray","3 days")],
    "Tomato_Mosaic_Virus": [("Virkon S","Potassium peroxymonosulfate","Virucide","10 g/L","Tool disinfection","N/A")],
    "Tomato_Yellow_Leaf_Curl_Virus": [("Movento 150 OD","Spirotetramat","Insecticide","1 ml/L","Foliar spray against whiteflies","7 days")],
    "Wheat_Brown_Rust": [("Tilt 250 EC","Propiconazole","Fungicide","1 ml/L","Foliar spray","30 days")],
    "Wheat_Yellow_Rust": [("Natura 250 EW","Tebuconazole","Fungicide","1 ml/L","Foliar spray","35 days")]
}

for key, meds in disease_medicines.items():
    did = disease_ids.get(key)
    if not did:
        continue
    for m in meds:
        cursor.execute("""
            INSERT INTO medicines
            (disease_id, name, active_ingredient, category, dosage, application, safety_interval)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (did, *m))

conn.commit()
conn.close()

print("All plants, diseases, and medicines inserted successfully.")
