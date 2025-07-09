import argparse
import csv
import yaml
import json
import random
from pathlib import Path


def read_fasta(file_path):
    """读取FASTA文件并返回找到的第一个序列"""
    sequence = []
    with open(file_path, 'r') as f:
        for line in f:
            line = line.strip()
            if line.startswith('>'):
                if sequence:  # 如果已经获取到序列，遇到下一个标题时停止
                    break
                continue
            sequence.append(line)
    if not sequence:
        raise ValueError(f"在FASTA文件中未找到序列: {file_path}")
    return ''.join(sequence)


def process_boltz(args):
    # 读取蛋白质序列
    protein_sequence = read_fasta(args.fasta)
    protein_name = Path(args.fasta).stem  # 获取不带扩展名的文件名作为蛋白质名称
    
    # 读取CSV文件
    with open(args.csv, 'r') as f:
        reader = csv.DictReader(f)
        # 检查是否存在'id'和'smiles'列
        if 'id' not in reader.fieldnames or 'smiles' not in reader.fieldnames:
            raise ValueError("CSV文件必须包含'id'和'smiles'列")
        
        for row in reader:
            compound_id = row['id'].strip()
            smiles = row['smiles'].strip()
            
            # 创建YAML数据
            yaml_data = {
                'version': 1,
                'sequences': [
                    {
                        'protein': {
                            'id': 'A',
                            'sequence': protein_sequence
                        }
                    },
                    {
                        'ligand': {
                            'id': 'B',
                            'smiles': smiles
                        }
                    }
                ],
                'properties': [
                    {
                        'affinity': {
                            'binder': 'B'
                        }
                    }
                ]
            }
            
            # 如果输出目录不存在则创建
            output_dir = Path(args.output_dir)
            output_dir.mkdir(parents=True, exist_ok=True)
            
            # 输出文件名
            output_filename = f"{protein_name}_{compound_id}.yaml"
            output_path = output_dir / output_filename
            
            # 写入YAML文件
            with open(output_path, 'w') as f_out:
                yaml.dump(yaml_data, f_out, sort_keys=False)
            
            print(f"已生成: {output_path}")


def process_protenix(args):
    # 从FASTA文件收集序列
    sequences = []
    
    # 处理蛋白质FASTA文件
    if args.protein_fasta:
        for fasta_file in args.protein_fasta:
            seq = read_fasta(fasta_file)
            sequences.append({
                'proteinChain': {
                    'sequence': seq,
                    'count': args.protein_count
                }
            })
    
    # 处理DNA FASTA文件
    if args.dna_fasta:
        for fasta_file in args.dna_fasta:
            seq = read_fasta(fasta_file)
            sequences.append({
                'dnaSequence': {
                    'sequence': seq,
                    'count': args.dna_count
                }
            })
    
    # 处理RNA FASTA文件
    if args.rna_fasta:
        for fasta_file in args.rna_fasta:
            seq = read_fasta(fasta_file)
            sequences.append({
                'rnaSequence': {
                    'sequence': seq,
                    'count': args.rna_count
                }
            })
    
    # 处理CCD配体
    ccd_ligands = []
    if args.ccd_ligand:
        ligand_parts = args.ccd_ligand.split(',')
        for part in ligand_parts:
            ligand, count = part.split(':')
            ccd_ligands.append({
                'ligand': {
                    'ligand': ligand.strip(),
                    'count': int(count.strip())
                }
            })
    
    # 确定'name'字段的蛋白质名称（使用第一个序列文件）
    sequence_files = args.protein_fasta or args.dna_fasta or args.rna_fasta
    if not sequence_files:
        raise ValueError("必须提供至少一个序列文件（蛋白质、DNA或RNA）")
    protein_name = Path(sequence_files[0]).stem
    
    # 读取CSV文件并生成条目
    entries = []
    with open(args.csv, 'r') as f:
        reader = csv.DictReader(f)
        # 检查是否存在必要的列
        if 'id' not in reader.fieldnames:
            raise ValueError("CSV文件必须包含'id'列")
        if 'smiles' not in reader.fieldnames:
            raise ValueError("CSV文件必须包含'smiles'列")
        
        for row in reader:
            compound_id = row['id'].strip()
            smiles = row['smiles'].strip()
            entry_name = f"{protein_name}_{compound_id}"
            
            # 组合基础序列、CCD配体和当前SMILES配体
            entry_sequences = sequences.copy()
            entry_sequences.extend(ccd_ligands)
            
            # 添加CSV中的SMILES配体
            entry_sequences.append({
                'ligand': {
                    'smiles': smiles,
                    'count': 1
                }
            })
            
            entries.append({
                'sequences': entry_sequences,
                'name': entry_name
            })
    
    # 写入JSON输出
    with open(args.output, 'w') as f_out:
        json.dump(entries, f_out, indent=4)
    
    print(f"已生成Protenix JSON文件: {args.output}")
    
    # 生成随机种子并写入seed.txt
    seed = random.randint(101, 999999)
    seed_file = Path(args.output).parent / 'seed.txt'
    with open(seed_file, 'w') as f_seed:
        f_seed.write(str(seed))
    print(f"已生成随机种子文件: {seed_file}")


def main():
    parser = argparse.ArgumentParser(description='为Boltz-2或Protenix生成输入文件')
    subparsers = parser.add_subparsers(dest='command', required=True)
    
    # Boltz子命令
    parser_boltz = subparsers.add_parser('boltz', help='生成Boltz-2 YAML输入文件')
    parser_boltz.add_argument('--fasta', required=True, help='蛋白质FASTA文件路径')
    parser_boltz.add_argument('--csv', required=True, help='包含化合物ID和SMILES的CSV文件（列：id, smiles）')
    parser_boltz.add_argument('--output-dir', default='.', help='YAML文件的输出目录（默认：当前目录）')
    parser_boltz.set_defaults(func=process_boltz)
    
    # Protenix子命令
    parser_protenix = subparsers.add_parser('protenix', help='生成Protenix JSON输入文件')
    parser_protenix.add_argument('--protein-fasta', nargs='*', help='蛋白质FASTA文件路径（一个或多个）')
    parser_protenix.add_argument('--protein-count', type=int, default=1, help='蛋白质序列的数量（默认：1）')
    parser_protenix.add_argument('--dna-fasta', nargs='*', help='DNA FASTA文件路径（一个或多个）')
    parser_protenix.add_argument('--dna-count', type=int, default=1, help='DNA序列的数量（默认：1）')
    parser_protenix.add_argument('--rna-fasta', nargs='*', help='RNA FASTA文件路径（一个或多个）')
    parser_protenix.add_argument('--rna-count', type=int, default=1, help='RNA序列的数量（默认：1）')
    parser_protenix.add_argument('--ccd-ligand', help='CCD配体，格式为"配体CCD名称:个数,配体CCD名称:个数" (e.g., "CCD_P4G:1,CCD_6OI:2")')
    parser_protenix.add_argument('--csv', required=True, help='CSV文件必须包含"id"和"smiles"列')
    parser_protenix.add_argument('--output', default='input.json', help='输出JSON文件名字 (默认: input.json)')
    parser_protenix.set_defaults(func=process_protenix)
    
    args = parser.parse_args()
    args.func(args)


if __name__ == '__main__':
    main()