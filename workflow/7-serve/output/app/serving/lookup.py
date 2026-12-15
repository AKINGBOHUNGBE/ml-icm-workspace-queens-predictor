"""Turn an address into one lot, no lot, or several lots."""

import re

WORDS = {
    "ST": "STREET", "AVE": "AVENUE", "AV": "AVENUE", "RD": "ROAD", "PL": "PLACE",
    "BLVD": "BOULEVARD", "DR": "DRIVE", "LN": "LANE", "CT": "COURT", "PKWY": "PARKWAY",
    "TER": "TERRACE", "TPKE": "TURNPIKE", "EXPY": "EXPRESSWAY", "CRES": "CRESCENT",
}
ZIP_AT_END = re.compile(r"\b(\d{5})(-\d{4})?\s*$")


def split_request(address):
    """'19-24 81 STREET, QUEENS, NY 11370' -> ('19-24 81 STREET', '11370')."""
    text = address.upper().strip()
    found = ZIP_AT_END.search(text)
    zip_code = found.group(1) if found else None
    street = text.split(",")[0]
    if zip_code and street.strip().endswith(zip_code):  # no commas: drop the ZIP and the place
        street = re.sub(r"\s+(QUEENS|NY|NEW YORK|\s)*\d{5}(-\d{4})?\s*$", "", street)
    return street, zip_code


def address_key(street):
    """The same key for '19-24 81ST ST.' and '19-24 81 STREET'."""
    words = re.sub(r"[^A-Z0-9\- ]", " ", street.upper()).split()
    if not words:
        return ""
    house, rest = words[0].replace("-", ""), words[1:]
    rest = [re.sub(r"^(\d+)(ST|ND|RD|TH)$", r"\1", word) for word in rest]
    rest = [WORDS.get(word, word) for word in rest]
    return " ".join([house] + rest)


class Lookup:
    def __init__(self, lots):
        self.lots = {}
        for lot in lots:
            if lot.get("address"):
                self.lots.setdefault(address_key(lot["address"]), []).append(lot)

    def find(self, address):
        street, zip_code = split_request(address)
        found = self.lots.get(address_key(street), [])
        if zip_code:
            found = [lot for lot in found if str(lot["zipcode"]) == zip_code]
        return found
