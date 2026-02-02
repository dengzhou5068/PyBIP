import argparse
import json
from pathlib import Path
from typing import Dict, List, Any
from commands.base import BaseCommand
from utils.csv_reader import read_compound_csv
from exceptions import InputGeneratorError


class SeedfoldCommand(BaseCommand):
    """
    生成Seedfold JSON输入文件的命令。
    """
    @staticmethod
    def add_arguments(parser: argparse.ArgumentParser) -> None:
        """
        为Seedfold子命令添加特有和通用的命令行参数。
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
            '--csv',
            required=True,
            help='包含化合物ID和SMILES的CSV文件（列：id, smiles）'
        )
        parser.add_argument(
            '--output',
            default='.',
            help='JSON文件的输出目录（默认：当前目录）'
        )

    def run(self) -> None:
        """
        执行Seedfold文件生成逻辑。
        """
        print("开始处理Seedfold输入文件生成...")
        
        # 收集所有序列和配体信息
        sequences, _ = self._collect_sequences(add_id=False)
        ccd_ligands = self._parse_ccd_ligands(add_id=False)
        compounds = read_compound_csv(self.args.csv)
        base_name = self._get_first_sequence_stem()
        
        output_dir = Path(self.args.output)
        output_dir.mkdir(parents=True, exist_ok=True)
        print(f"输出目录: {output_dir.absolute()}")

        for compound in compounds:
            self._generate_json(base_name, sequences, ccd_ligands, compound, output_dir)

        print(f"Seedfold输入文件生成完成，共处理{len(compounds)}个化合物。")

    def _generate_json(self, base_name: str, sequences: List[Dict[str, Any]],
                      ccd_ligands: List[Dict[str, Any]], compound: Dict[str, str], output_dir: Path) -> None:
        """
        生成单个Seedfold JSON文件。

        Args:
            base_name (str): 输出文件名的基础前缀（来自第一个序列文件）。
            sequences (List[Dict[str, Any]]): 序列信息列表。
            ccd_ligands (List[Dict[str, Any]]): CCD配体信息列表。
            compound (Dict[str, str]): 当前化合物的ID和SMILES。
            output_dir (Path): 输出目录路径。
        """
        # 生成Seedfold格式的实体列表
        seedfold_entities = []
        
        # 处理蛋白质、DNA、RNA序列
        for seq_item in sequences:
            if 'protein' in seq_item or 'proteinChain' in seq_item:
                seq_data = seq_item.get('protein') or seq_item.get('proteinChain')
                seedfold_entities.append({
                    'entity': 'Protein',
                    'copies': seq_data['count'],
                    'sequence': seq_data['sequence']
                })
            elif 'dna' in seq_item:
                seq_data = seq_item['dna']
                seedfold_entities.append({
                    'entity': 'DNA',
                    'copies': seq_data['count'],
                    'sequence': seq_data['sequence']
                })
            elif 'rna' in seq_item:
                seq_data = seq_item['rna']
                seedfold_entities.append({
                    'entity': 'RNA',
                    'copies': seq_data['count'],
                    'sequence': seq_data['sequence']
                })
        
        # 处理CCD配体
        for ligand_item in ccd_ligands:
            ligand_data = ligand_item['ligand']
            seedfold_entities.append({
                'entity': 'Ligand/Ion-CCD',
                'copies': ligand_data['count'],
                'sequence': ligand_data.get('ccd') or ligand_data.get('ligand')
            })
        
        # 处理当前化合物配体
        seedfold_entities.append({
            'entity': 'Ligand-Smiles',
            'copies': 1,
            'sequence': compound['smiles']
        })
        
        # 构建符合模板格式的完整任务对象
        seedfold_job = {
            'job_name': f"{base_name}_{compound['id']}",
            'model': 'SeedFold-Linear_v1.0.0',
            'entities': seedfold_entities
        }
        
        # 生成输出文件名
        output_filename = f"{base_name}_{compound['id']}.json"
        output_path = output_dir / output_filename
        
        # 写入JSON文件
        try:
            with open(output_path, 'w', encoding='utf-8') as f_out:
                json.dump([seedfold_job], f_out, indent=4, ensure_ascii=False)
            print(f"已生成Seedfold JSON文件: {output_path}")
        except Exception as e:
            raise InputGeneratorError(f"写入JSON文件失败: {output_path}, 错误: {str(e)}", error_code=303) from e