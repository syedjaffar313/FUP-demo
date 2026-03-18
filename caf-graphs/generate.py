import matplotlib.pyplot as plt
from styles import COLORS, FIGSIZE_WIDE, FIGSIZE_TALL
from data import CAF_PILLARS, DELIVERY_MODEL
import os

os.makedirs("output", exist_ok=True)

# -----------------------------
# GRAPH 1: CAF SERVICE LANDSCAPE
# -----------------------------
plt.figure(figsize=FIGSIZE_TALL)

y_pos = 0
for pillar, services in CAF_PILLARS.items():
    for service in services:
        plt.barh(
            y_pos,
            1,
            color=COLORS.get(
                pillar.split()[0].lower(), COLORS["neutral"]
            )
        )
        plt.text(0.02, y_pos, service, va="center")
        y_pos += 1
    y_pos += 0.7  # spacing between pillars

plt.title("Cloud Accelerate Factory – Service Landscape")
plt.axis("off")
plt.tight_layout()
plt.savefig("output/caf_service_landscape.png")
plt.close()

# --------------------------------
# GRAPH 2: DELIVERY MODEL (RACI)
# --------------------------------
plt.figure(figsize=FIGSIZE_WIDE)

roles = list(DELIVERY_MODEL.keys())
counts = [len(v) for v in DELIVERY_MODEL.values()]

plt.bar(roles, counts, color=[COLORS["infra"], COLORS["apps"], COLORS["neutral"]])
plt.title("Cloud Accelerate Factory – Joint Delivery Model")
plt.ylabel("Responsibility Areas")

for i, role in enumerate(roles):
    plt.text(i, counts[i] + 0.1, ", ".join(DELIVERY_MODEL[role]),
             ha="center", fontsize=9, rotation=90)

plt.tight_layout()
plt.savefig("output/caf_delivery_model.png")
plt.close()

# --------------------------------
# GRAPH 3: PILLAR COVERAGE
# --------------------------------
plt.figure(figsize=FIGSIZE_WIDE)

pillar_names = list(CAF_PILLARS.keys())
pillar_sizes = [len(v) for v in CAF_PILLARS.values()]

plt.bar(
    pillar_names,
    pillar_sizes,
    color=[
        COLORS["infra"],
        COLORS["apps"],
        COLORS["data"],
        COLORS["security"],
        COLORS["resiliency"]
    ]
)

plt.title("CAF Coverage by Pillar")
plt.ylabel("Number of Factory Offerings")
plt.tight_layout()
plt.savefig("output/caf_pillar_coverage.png")
plt.close()

print("✅ CAF graphics generated successfully in /output")
