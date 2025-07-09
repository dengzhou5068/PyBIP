

# PyBIP

PyBIP is a tool for generating input files for Boltz-2 and Protenix.

## Features

- Reads protein sequences from FASTA files.
- Reads compound IDs and SMILES from CSV files.
- Generates YAML input files required by Boltz-2.
- Generates JSON input files required by Protenix.
- Supports proteins, DNA, and RNA sequences.
- Supports CCD ligands.

## Usage

### Generate a Boltz-2 YAML Input File

```bash
python pybip.py boltz --fasta protein.fasta --csv compound.csv --output-dir output_directory
```

### Generate a Protenix JSON Input File

```bash
python pybip.py protenix --protein-fasta protein.fasta --dna-fasta DNA.fasta --rna-fasta RNA.fasta --ccd-ligand ligand_info --csv compound.csv --output output_file
```

## Notes

- The CSV file must contain `id` and `smiles` columns.
- If no output directory is specified, the current directory is used by default.
- The script will automatically create the output directory if it does not exist.
- The Protenix command generates a random seed and writes it to a file named `seed.txt`.