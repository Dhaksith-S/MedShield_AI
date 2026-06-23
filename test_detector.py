from combined_detector import detect_attack

result = detect_attack(

    glucose=350,
    dosage=50,
    hour=3,
    frequency=40,

    basal=1,
    carbs=10,
    correction=1
)

print(result)