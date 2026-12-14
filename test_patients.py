
from patient_manager import get_all_patients

patients = get_all_patients()

print("\nLUMLEY HOSPITAL - REGISTERED PATIENTS")

for patient in patients:
    print(patient)
