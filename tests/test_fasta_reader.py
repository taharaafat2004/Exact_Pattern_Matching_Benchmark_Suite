import os
import tempfile
import unittest

from src.fasta_reader import get_record_by_id, read_fasta, validate_dna


class FastaReaderTests(unittest.TestCase):
    def write_temp_fasta(self, content):
        temporary = tempfile.NamedTemporaryFile(
            mode="w", encoding="utf-8", delete=False, suffix=".fasta"
        )
        temporary.write(content)
        temporary.close()
        self.addCleanup(lambda: os.path.exists(temporary.name) and os.remove(temporary.name))
        return temporary.name

    def test_reads_multiple_records_and_multiline_sequence(self):
        file_path = self.write_temp_fasta(
            ">gene1 first example\nacgt\nAC\n>gene2 second example\nTTGG\n"
        )
        records = read_fasta(file_path)
        self.assertEqual(len(records), 2)
        self.assertEqual(records[0]["id"], "gene1")
        self.assertEqual(records[0]["description"], "first example")
        self.assertEqual(records[0]["sequence"], "ACGTAC")
        self.assertEqual(records[1]["sequence"], "TTGG")

    def test_invalid_dna_symbol_is_rejected(self):
        with self.assertRaises(ValueError):
            validate_dna("ACGTN")

    def test_empty_sequence_is_rejected(self):
        with self.assertRaises(ValueError):
            validate_dna("   ")

    def test_sequence_before_header_is_rejected(self):
        file_path = self.write_temp_fasta("ACGT\n>gene1\nACGT\n")
        with self.assertRaises(ValueError):
            read_fasta(file_path)

    def test_record_lookup(self):
        records = [{"id": "a", "sequence": "ACGT"}]
        self.assertEqual(get_record_by_id(records, "a")["sequence"], "ACGT")
        with self.assertRaises(ValueError):
            get_record_by_id(records, "missing")


if __name__ == "__main__":
    unittest.main()
