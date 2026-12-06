"""Small FASTA reader and strict DNA validation helpers."""


def validate_dna(sequence):
    """Return an uppercase DNA sequence or raise ValueError for invalid input."""
    cleaned = "".join(sequence.split()).upper()

    if cleaned == "":
        raise ValueError("DNA sequence is empty.")

    invalid_symbols = sorted(set(cleaned) - set("ACGT"))

    if invalid_symbols:
        invalid_text = ", ".join(invalid_symbols)
        raise ValueError("Invalid DNA symbol(s): " + invalid_text)

    return cleaned


def read_fasta(file_path):
    """Read all FASTA records and return dictionaries with id, description, sequence."""
    records = []
    current_header = None
    current_sequence = []

    def save_current_record():
        if current_header is None:
            return

        sequence = "".join(current_sequence)
        sequence = validate_dna(sequence)
        header_parts = current_header.split(maxsplit=1)
        record_id = header_parts[0]
        description = header_parts[1] if len(header_parts) > 1 else ""

        records.append({
            "id": record_id,
            "description": description,
            "sequence": sequence,
        })

    with open(file_path, "r", encoding="utf-8") as fasta_file:
        for line_number, line in enumerate(fasta_file, start=1):
            line = line.strip()

            if line == "":
                continue

            if line.startswith(">"):
                save_current_record()
                current_header = line[1:].strip()
                current_sequence = []

                if current_header == "":
                    raise ValueError("FASTA header is empty at line " + str(line_number))
            else:
                if current_header is None:
                    raise ValueError(
                        "Sequence data appears before the first FASTA header "
                        "at line " + str(line_number)
                    )

                current_sequence.append("".join(line.split()))

    save_current_record()

    if len(records) == 0:
        raise ValueError("The FASTA file contains no records.")

    return records


def get_record_by_id(records, record_id):
    """Return a record by its exact FASTA identifier."""
    for record in records:
        if record["id"] == record_id:
            return record

    raise ValueError("FASTA record not found: " + record_id)
