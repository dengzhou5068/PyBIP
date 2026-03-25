import argparse
import yaml
from pathlib import Path
from typing import Dict, List, Any
from commands.base import BaseCommand
from utils.csv_reader import read_compound_csv
from exceptions import InputGeneratorError


class BoltzCommand(BaseCommand):
    """
    生成Boltz-2 YAML输入文件的命令。
    """
    @staticmethod
    def add_arguments(parser: argparse.ArgumentParser) -> None:
        """
        为Boltz子命令添加特有和通用的命令行参数。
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
            help='YAML文件的输出目录（默认：当前目录）'
        )
        parser.add_argument(
            '--pocket',
            help='口袋约束YAML文件路径，其内容将被直接添加到生成的YAML文件末尾'
        )
        parser.add_argument(
            '--affinity',
            type=lambda x: str(x).lower() == 'true',
            default=True,
            help='是否在输出YAML中包含亲和力计算部分（默认：true）'
        )

    def run(self) -> None:
        """
        执行Boltz文件生成逻辑。
        """
        print("开始处理Boltz输入文件生成...")
        
        # Boltz 需要 ID，所以传递 add_id=True
        sequences, _ = self._collect_sequences(add_id=True)
        ccd_ligands = self._parse_ccd_ligands(add_id=True)
        compounds = read_compound_csv(self.args.csv)
        base_name = self._get_first_sequence_stem()
        
        output_dir = Path(self.args.output)
        output_dir.mkdir(parents=True, exist_ok=True)
        print(f"输出目录: {output_dir.absolute()}")

        for compound in compounds:
            self._generate_yaml(base_name, sequences, ccd_ligands, compound, output_dir)

        print(f"Boltz输入文件生成完成，共处理{len(compounds)}个化合物。")

    def _generate_yaml(self, base_name: str, sequences: List[Dict[str, Any]],
                       ccd_ligands: List[Dict[str, Any]], compound: Dict[str, str], output_dir: Path) -> None:
        """
        生成单个Boltz YAML文件。

        Args:
            base_name (str): 输出文件名的基础前缀。
            sequences (List[Dict[str, Any]]): 序列信息列表。
            ccd_ligands (List[Dict[str, Any]]): CCD配体信息列表。
            compound (Dict[str, str]): 当前化合物的ID和SMILES。
            output_dir (Path): 输出目录路径。
        """
        # 合并所有序列和配体
        all_entities = sequences.copy()
        all_entities.extend(ccd_ligands)
        # 添加化合物配体 (Boltz中化合物通常是binder，id为B)
        all_entities.append({
            'ligand': {
                'id': 'B',  # Boltz通常使用'B'作为binder的ID
                'smiles': compound['smiles'],
                'count': 1
            }
        })

        yaml_data = {
            'version': 1,
            'sequences': all_entities
        }
        
        # 根据 --affinity 选项决定是否添加亲和力计算部分
        if self.args.affinity:
            yaml_data['properties'] = [
                {
                    'affinity': {
                        'binder': 'B'
                    }
                }
            ]

        output_filename = f"{base_name}_{compound['id']}.yaml"
        output_path = output_dir / output_filename

        try:
            with open(output_path, 'w', encoding='utf-8') as f_out:
                yaml.dump(yaml_data, f_out, sort_keys=False, allow_unicode=True)
                # 如果提供了pocket文件，将其内容直接追加到末尾
                if self.args.pocket:
                    with open(self.args.pocket, 'r', encoding='utf-8') as pocket_file:
                        pocket_content = pocket_file.read()
                        f_out.write(pocket_content)
            print(f"已生成Boltz YAML文件: {output_path}")
        except Exception as e:
            raise InputGeneratorError(f"写入YAML文件失败: {output_path}, 错误: {str(e)}", error_code=301) from e
