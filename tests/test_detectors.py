from promptshield.detectors import PIIDetector
from promptshield.verhoeff import validate_verhoeff, generate_verhoeff_number

def test_detect_aadhaar():
    d = PIIDetector(seed=42)
    val = generate_verhoeff_number("23635412891")
    formatted = f"{val[:4]} {val[4:8]} {val[8:]}"
    matches = d.detect_all(f"Aadhaar: {formatted}")
    assert len(matches) == 1
    assert matches[0].pii_type == "AADHAAR"
    assert matches[0].original == formatted

def test_detect_pan():
    d = PIIDetector(seed=42)
    matches = d.detect_all("PAN card is ABCDE1234F.")
    assert len(matches) == 1
    assert matches[0].pii_type == "PAN"
    assert matches[0].original == "ABCDE1234F"

def test_detect_upi():
    d = PIIDetector(seed=42)
    matches = d.detect_all("Pay to user@oksbi or rahul@ybl")
    assert len(matches) == 2
    assert [m.pii_type for m in matches] == ["UPI", "UPI"]

def test_detect_mobile():
    d = PIIDetector(seed=42)
    matches = d.detect_all("Contact: +91 9876543210 or 8765432109")
    assert len(matches) == 2
    assert all(m.pii_type == "MOBILE" for m in matches)

def test_detect_ifsc():
    d = PIIDetector(seed=42)
    matches = d.detect_all("IFSC code is SBIN0001234")
    assert len(matches) == 1
    assert matches[0].pii_type == "IFSC"

def test_detect_email():
    d = PIIDetector(seed=42)
    matches = d.detect_all("Email: user@example.com")
    assert len(matches) == 1
    assert matches[0].pii_type == "EMAIL"

def test_detect_name():
    d = PIIDetector(seed=42)
    text = "Student Name: Rajesh Sharma\nApplicant: Suresh Reddy"
    matches = d.detect_all(text)
    types = [m.pii_type for m in matches]
    assert types == ["NAME", "NAME"]

def test_detect_bank_and_pincode():
    d = PIIDetector(seed=42)
    text = "Bank A/c No: 38491029481, Address PIN Code: 500007"
    matches = d.detect_all(text)
    types = [m.pii_type for m in matches]
    assert "BANK_ACCOUNT" in types
    assert "PINCODE" in types

def test_surrogate_aadhaar_validity():
    d = PIIDetector(seed=42)
    surrogate = d.generate_surrogate("AADHAAR", "2363 5412 8913")
    digits = "".join(ch for ch in surrogate if ch.isdigit())
    assert len(digits) == 12
    assert validate_verhoeff(digits) is True

def test_detect_dob_and_passport():
    d = PIIDetector(seed=42)
    text = "DOB: 15/08/2003, Passport No: Z4829103"
    matches = d.detect_all(text)
    assert [(m.pii_type, m.original) for m in matches] == [("DOB", "15/08/2003"), ("PASSPORT", "Z4829103")]

def test_detect_usecase_names_and_address_pincode():
    d = PIIDetector(seed=42)
    text = (
        "My name is Nacy wheeler i got rank 10 in hyderabad 500039 area.\n"
        "Father's Name: Suresh Rao | Scholar Name: Ananya Reddy\n"
        "Venue PIN Code: 500015"
    )
    matches = d.detect_all(text)
    found = [(m.pii_type, m.original) for m in matches]
    assert ("NAME", "Nacy wheeler") in found
    assert ("NAME", "Suresh Rao") in found
    assert ("NAME", "Ananya Reddy") in found
    assert ("PINCODE", "500039") in found
    assert ("PINCODE", "500015") not in found
