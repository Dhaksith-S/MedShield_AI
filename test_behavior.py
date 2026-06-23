from behavior_detector import detect_behavior

result = detect_behavior(
    glucose=350,
    dosage=50,
    basal=1,
    carbs=10,
    correction=1,
    freq=40,
    hour=3
)

print(result)