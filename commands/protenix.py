import argparse
import json
from pathlib import Path
from typing import Dict, List, Any
from commands.base import BaseCommand
from utils.csv_reader import read_compound_csv
from utils.seed import generate_random_seed
from exceptions import InputGeneratorError


class ProtenixCommand(BaseCommand):
    """
    生成Protenix JSON输入文件的命令。
    """
    @staticmethod
    def add_arguments(parser: argparse.ArgumentParser) -> None:
        """
        为Protenix子命令添加特有和通用的命令行参数。
        """
        parser.add_argument(
            '--protein',
            help='蛋白质FASTA文件路径和数量，格式为"路径:数量,路径:数量" (e.g., "file1.fasta:2,file2.fasta:3")'
        )
        parser.add_argument(
            '--dna',
            help='DNA FASTA文件路径和数量，格式同上'
        )
        parser.add_argument(
            '--rna',
            help='RNA FASTA文件路径和数量，格式同上'
        )
        parser.add_argument(
            '--ccd',
            help='CCD配体，格式为"配体CCD名称:个数,配体CCD名称:个数" (e.g., "CCD_P4G:1,CCD_6OI:2")'
        )
        parser.add_argument(
            '--ion',
            help='离子，格式为"离子CCD名称:个数,离子CCD名称:个数" (e.g., "CCD_NA:1,CCD_CL:2")'
        )
        parser.add_argument(
            '--csv',
            required=True,
            help='包含化合物ID和SMILES的CSV文件（列：id, smiles）'
        )
        parser.add_argument(
            '--output',
            default='input.json',
            help='输出JSON文件名字 (默认: input.json)'
        )

    def run(self) -> None:
        """
        执行Protenix文件生成逻辑。
        """
        print("开始处理Protenix输入文件生成...")
        
        # Protenix 不需要 ID，所以传递 add_id=False
        sequences, _ = self._collect_sequences(add_id=False)
        ccd_ligands = self._parse_ccd_ligands(add_id=False)
        ions = self._parse_ions(add_id=False)
        compounds = read_compound_csv(self.args.csv)
        
        # Protenix的name字段通常基于蛋白质名称，这里沿用原逻辑
        protein_base_name = self._get_first_sequence_stem()
        
        entries = self._generate_entries(protein_base_name, sequences, ccd_ligands, ions, compounds)
        self._write_json_output(entries)
        
        # 生成随机种子文件
        seed_path = Path(self.args.output).parent / 'seed.txt'
        generate_random_seed(str(seed_path))

        print(f"Protenix输入文件生成完成: {self.args.output}")

    def _generate_entries(self, protein_base_name: str, sequences: List[Dict[str, Any]],
                         ccd_ligands: List[Dict[str, Any]], ions: List[Dict[str, Any]], compounds: List[Dict[str, str]]) -> List[Dict[str, Any]]:
        """
        生成所有Protenix条目。

        Args:
            protein_base_name (str): 蛋白质文件的基础名称，用于构建条目名称。
            sequences (List[Dict[str, Any]]): 序列信息列表。
            ccd_ligands (List[Dict[str, Any]]): CCD配体信息列表。
            ions (List[Dict[str, Any]]): 离子信息列表。
            compounds (List[Dict[str, str]]): 化合物信息列表。

        Returns:
            List[Dict[str, Any]]: 包含所有Protenix条目的列表。
        """
        entries: List[Dict[str, Any]] = []
        for compound in compounds:
            entry_sequences = sequences.copy()
            entry_sequences.extend(ccd_ligands)
            entry_sequences.extend(ions)
            
            # 化合物配体，Protenix使用'ligand'而不是'smiles'
            entry_sequences.append({
                'ligand': {
                    'ligand': compound['smiles'],
                    'count': 1
                }
            })

            entries.append({
                'sequences': entry_sequences,
                'name': f"{protein_base_name}_{compound['id']}"
            })
        return entries

    def _write_json_output(self, entries: List[Dict[str, Any]]) -> None:
        """
        写入JSON输出文件。

        Args:
            entries (List[Dict[str, Any]]): 要写入JSON文件的条目列表。

        Raises:
            InputGeneratorError: 当写入JSON文件失败时抛出。
        """
        output_path = Path(self.args.output)
        try:
            output_path.parent.mkdir(parents=True, exist_ok=True)
            with open(output_path, 'w', encoding='utf-8') as f_out:
                json.dump(entries, f_out, indent=4, ensure_ascii=False)
            print(f"已生成Protenix JSON文件: {output_path}")
        except Exception as e:
            raise InputGeneratorError(f"写入JSON文件失败: {output_path}, 错误: {str(e)}", error_code=302) from e
