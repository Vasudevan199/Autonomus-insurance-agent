import os
import re
import json

# ---------- Read FNOL file ----------
def read_fnol_file(file_path):
    if file_path.endswith(".txt"):
        with open(file_path, "r", encoding="utf-8") as file:
            return file.read()
    else:
        raise ValueError("Unsupported file format")

# ---------- Extract fields ----------
def extract_fields(text):
    fields = {}

    patterns = {
        "policyNumber": r"Policy Number:\s*(.*)",
        "policyholderName": r"Policyholder Name:\s*(.*)",
        "effectiveDates": r"Policy Effective Dates:\s*(.*)",
        "incidentDate": r"Incident Date:\s*(.*)",
        "incidentTime": r"Incident Time:\s*(.*)",
        "incidentLocation": r"Incident Location:\s*(.*)",
        "description": r"Incident Description:\s*(.*)",
        "claimant": r"Claimant:\s*(.*)",
        "contactDetails": r"Contact Details:\s*(.*)",
        "assetType": r"Asset Type:\s*(.*)",
        "assetId": r"Asset ID:\s*(.*)",
        "estimatedDamage": r"Estimated Damage:\s*(.*)",
        "claimType": r"Claim Type:\s*(.*)",
        "attachments": r"Attachments:\s*(.*)",
        "initialEstimate": r"Initial Estimate:\s*(.*)"
    }

    for field, pattern in patterns.items():
        match = re.search(pattern, text, re.IGNORECASE)
        fields[field] = match.group(1).strip() if match else None

    # Convert numeric fields
    if fields["estimatedDamage"]:
        fields["estimatedDamage"] = int(fields["estimatedDamage"])
    if fields["initialEstimate"]:
        fields["initialEstimate"] = int(fields["initialEstimate"])

    return fields

# ---------- Find missing mandatory fields ----------
def find_missing_fields(extracted_fields):
    mandatory_fields = [
        "policyNumber",
        "policyholderName",
        "incidentDate",
        "description",
        "claimType",
        "estimatedDamage",
        "initialEstimate"
    ]

    return [f for f in mandatory_fields if not extracted_fields.get(f)]

# ---------- Route claim ----------
def route_claim(fields, missing_fields):
    description = (fields.get("description") or "").lower()
    claim_type = (fields.get("claimType") or "").lower()
    damage = fields.get("estimatedDamage", 0)

    if missing_fields:
        return (
            "Manual review",
            f"Mandatory fields missing: {', '.join(missing_fields)}."
        )

    if any(word in description for word in ["fraud", "inconsistent", "staged"]):
        return (
            "Investigation Flag",
            "Incident description contains potential fraud indicators."
        )

    if claim_type == "injury":
        return (
            "Specialist Queue",
            "Claim type involves injury and requires specialist handling."
        )

    if damage < 25000:
        return (
            "Fast-track",
            f"Estimated damage is ₹{damage}, which is below the ₹25,000 fast-track threshold."
        )

    return (
        "Standard Claims Processing",
        f"Estimated damage is ₹{damage}, requiring standard claim processing."
    )

# ---------- Main ----------
if __name__ == "__main__":
    fnol_folder = "fnol_samples"

    for file_name in os.listdir(fnol_folder):
        if file_name.endswith(".txt"):
            print("\n==============================")
            print(f"Processing file: {file_name}")
            print("==============================")

            file_path = os.path.join(fnol_folder, file_name)
            text = read_fnol_file(file_path)

            extracted_fields = extract_fields(text)
            missing_fields = find_missing_fields(extracted_fields)

            route, reasoning = route_claim(extracted_fields, missing_fields)

            final_output = {
                "extractedFields": extracted_fields,
                "missingFields": missing_fields,
                "recommendedRoute": route,
                "reasoning": reasoning
            }

            print(json.dumps(final_output, indent=2, ensure_ascii=False))
