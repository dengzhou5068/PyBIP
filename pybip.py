import argparse
import csv
import json
import logging
import random
from pathlib import Path
from typing import Dict, List, Optional, Tuple, Any, Union

# 配置日志
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


class InputGeneratorError(Exception):
    """输入文件生成器自定义异常类"""
    pass


def read_fasta(file_path: str) -> str:
    """读取FASTA文件并返回找到的第一个序列

    Args:
        file_path: FASTA文件路径

    Returns:
        str: 提取到的序列字符串

    Raises:
        InputGeneratorError: 当FASTA文件中未找到序列时抛出
    """
    sequence = []
    try:
        with open(file_path, 'r') as f:
            for line in f:
                line = line.strip()
                if line.startswith('>'):
                    if sequence:  # 如果已经获取到序列，遇到下一个标题时停止
                        break
                    continue
                sequence.append(line)
    except Exception as e:
        raise InputGeneratorError(f"读取FASTA文件失败: {str(e)}") from e

    if not sequence:
        raise InputGeneratorError(f"在FASTA文件中未找到序列: {file_path}")
    return ''.join(sequence)


def read_compound_csv(file_path: str) -> List[Dict[str, str]]:
    """读取包含化合物信息的CSV文件

    Args:
        file_path: CSV文件路径

    Returns:
        List[Dict[str, str]]: 化合物信息列表，每个元素为包含'id'和'smiles'的字典

    Raises:
        InputGeneratorError: 当CSV文件缺少必要列或读取失败时抛出
    """
    try:
        with open(file_path, 'r') as f:
            reader = csv.DictReader(f)
            # 检查是否存在必要的列
            required_columns = {'id', 'smiles'}
            if not required_columns.issubset(reader.fieldnames):
                missing = required_columns - set(reader.fieldnames or [])
                raise InputGeneratorError(f"CSV文件缺少必要的列: {', '.join(missing)}")

            compounds = []
            for row_num, row in enumerate(reader, 2):  # 行号从2开始(标题行是1)
                compound_id = row['id'].strip()
                smiles = row['smiles'].strip()
                if not compound_id or not smiles:
                    logger.warning(f"CSV文件第{row_num}行数据不完整，已跳过")
                    continue
                compounds.append({'id': compound_id, 'smiles': smiles})

            if not compounds:
                raise InputGeneratorError("CSV文件中未找到有效的化合物数据")
            return compounds
    except Exception as e:
        raise InputGeneratorError(f"读取CSV文件失败: {str(e)}") from e


def generate_random_seed(seed_path: str, min_value: int = 101, max_value: int = 999999) -> int:
    """生成随机种子并写入文件

    Args:
        seed_path: 种子文件保存路径
        min_value: 随机种子最小值
        max_value: 随机种子最大值

    Returns:
        int: 生成的随机种子值

    Raises:
        InputGeneratorError: 当写入种子文件失败时抛出
    """
    seed = random.randint(min_value, max_value)
    try:
        with open(seed_path, 'w') as f_seed:
            f_seed.write(str(seed))
        logger.info(f"随机种子已生成: {seed_path}")
        return seed
    except Exception as e:
        raise InputGeneratorError(f"写入种子文件失败: {str(e)}") from e


class Command:
    """命令基类"""
    def __init__(self, args: argparse.Namespace):
        self.args = args

    @staticmethod
    def add_arguments(parser: argparse.ArgumentParser) -> None:
        """添加命令行参数"""
        pass

    def run(self) -> None:
        """执行命令"""
        raise NotImplementedError("子类必须实现run方法")


class BoltzCommand(Command):
    """生成Boltz-2 YAML输入文件的命令"""
    @staticmethod
    def add_arguments(parser: argparse.ArgumentParser) -> None:
        parser.add_argument('--fasta', required=True, help='蛋白质FASTA文件路径')
        parser.add_argument('--csv', required=True, help='包含化合物ID和SMILES的CSV文件（列：id, smiles）')
        parser.add_argument('--output-dir', default='.', help='YAML文件的输出目录（默认：当前目录）')

    def run(self) -> None:
        try:
            # 读取输入数据
            logger.info(f"开始处理Boltz输入文件生成")
            protein_sequence = read_fasta(self.args.fasta)
            protein_name = Path(self.args.fasta).stem
            compounds = read_compound_csv(self.args.csv)

            # 创建输出目录
            output_dir = Path(self.args.output_dir)
            output_dir.mkdir(parents=True, exist_ok=True)
            logger.info(f"输出目录: {output_dir.absolute()}")

            # 生成YAML文件
            for compound in compounds:
                self._generate_yaml(protein_name, protein_sequence, compound, output_dir)

            logger.info(f"Boltz输入文件生成完成，共处理{len(compounds)}个化合物")
        except InputGeneratorError as e:
            logger.error(f"Boltz文件生成失败: {str(e)}")
            raise SystemExit(1)

    def _generate_yaml(self, protein_name: str, sequence: str, compound: Dict[str, str], output_dir: Path) -> None:
        """生成单个Boltz YAML文件"""
        yaml_data = {
            'version': 1,
            'sequences': [
                {
                    'protein': {
                        'id': 'A',
                        'sequence': sequence
                    }
                },
                {
                    'ligand': {
                        'id': 'B',
                        'smiles': compound['smiles']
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

        output_filename = f"{protein_name}_{compound['id']}.yaml"
        output_path = output_dir / output_filename

        try:
            with open(output_path, 'w') as f_out:
                import yaml
                yaml.dump(yaml_data, f_out, sort_keys=False, allow_unicode=True)
            logger.info(f"已生成: {output_path}")
        except Exception as e:
            raise InputGeneratorError(f"写入YAML文件失败: {str(e)}") from e


class ProtenixCommand(Command):
    """生成Protenix JSON输入文件的命令"""
    @staticmethod
    def add_arguments(parser: argparse.ArgumentParser) -> None:
        parser.add_argument('--protein-fasta', nargs='*', help='蛋白质FASTA文件路径（一个或多个）')
        parser.add_argument('--protein-count', type=int, default=1, help='蛋白质序列的数量（默认：1）')
        parser.add_argument('--dna-fasta', nargs='*', help='DNA FASTA文件路径（一个或多个）')
        parser.add_argument('--dna-count', type=int, default=1, help='DNA序列的数量（默认：1）')
        parser.add_argument('--rna-fasta', nargs='*', help='RNA FASTA文件路径（一个或多个）')
        parser.add_argument('--rna-count', type=int, default=1, help='RNA序列的数量（默认：1）')
        parser.add_argument('--ccd-ligand', help='CCD配体，格式为"配体CCD名称:个数,配体CCD名称:个数" (e.g., "CCD_P4G:1,CCD_6OI:2")')
        parser.add_argument('--csv', required=True, help='CSV文件必须包含"id"和"smiles"列')
        parser.add_argument('--output', default='input.json', help='输出JSON文件名字 (默认: input.json)')

    def run(self) -> None:
        try:
            logger.info(f"开始处理Protenix输入文件生成")
            # 收集序列信息
            sequences = self._collect_sequences()
            # 收集CCD配体
            ccd_ligands = self._parse_ccd_ligands()
            # 读取化合物信息
            compounds = read_compound_csv(self.args.csv)
            # 确定蛋白质名称
            protein_name = self._get_protein_name()
            # 生成条目
            entries = self._generate_entries(protein_name, sequences, ccd_ligands, compounds)
            # 写入JSON文件
            self._write_json_output(entries)
            # 生成随机种子
            seed_path = Path(self.args.output).parent / 'seed.txt'
            generate_random_seed(str(seed_path))

            logger.info(f"Protenix输入文件生成完成: {self.args.output}")
        except InputGeneratorError as e:
            logger.error(f"Protenix文件生成失败: {str(e)}")
            raise SystemExit(1)

    def _collect_sequences(self) -> List[Dict[str, Any]]:
        """收集所有序列信息"""
        sequences = []

        # 处理蛋白质FASTA文件
        if self.args.protein_fasta:
            for fasta_file in self.args.protein_fasta:
                seq = read_fasta(fasta_file)
                sequences.append({
                    'proteinChain': {
                        'sequence': seq,
                        'count': self.args.protein_count
                    }
                })

        # 处理DNA FASTA文件
        if self.args.dna_fasta:
            for fasta_file in self.args.dna_fasta:
                seq = read_fasta(fasta_file)
                sequences.append({
                    'dnaSequence': {
                        'sequence': seq,
                        'count': self.args.dna_count
                    }
                })

        # 处理RNA FASTA文件
        if self.args.rna_fasta:
            for fasta_file in self.args.rna_fasta:
                seq = read_fasta(fasta_file)
                sequences.append({
                    'rnaSequence': {
                        'sequence': seq,
                        'count': self.args.rna_count
                    }
                })

        if not sequences:
            raise InputGeneratorError("必须提供至少一个序列文件（蛋白质、DNA或RNA）")
        return sequences

    def _parse_ccd_ligands(self) -> List[Dict[str, Any]]:
        """解析CCD配体参数"""
        ccd_ligands = []
        if self.args.ccd_ligand:
            try:
                ligand_parts = self.args.ccd_ligand.split(',')
                for part in ligand_parts:
                    ligand, count = part.split(':')
                    ccd_ligands.append({
                        'ligand': {
                            'ligand': ligand.strip(),
                            'count': int(count.strip())
                        }
                    })
            except ValueError as e:
                raise InputGeneratorError(f"CCD配体格式错误，请使用'配体CCD名称:个数'格式: {str(e)}") from e
        return ccd_ligands

    def _get_protein_name(self) -> str:
        """获取蛋白质名称"""
        sequence_files = self.args.protein_fasta or self.args.dna_fasta or self.args.rna_fasta
        return Path(sequence_files[0]).stem

    def _generate_entries(self, protein_name: str, sequences: List[Dict[str, Any]],
                         ccd_ligands: List[Dict[str, Any]], compounds: List[Dict[str, str]]) -> List[Dict[str, Any]]:
        """生成所有条目"""
        entries = []
        for compound in compounds:
            entry_sequences = sequences.copy()
            entry_sequences.extend(ccd_ligands)
            entry_sequences.append({
                'ligand': {
                    'smiles': compound['smiles'],
                    'count': 1
                }
            })

            entries.append({
                'sequences': entry_sequences,
                'name': f"{protein_name}_{compound['id']}"
            })
        return entries

    def _write_json_output(self, entries: List[Dict[str, Any]]) -> None:
        """写入JSON输出文件"""
        try:
            with open(self.args.output, 'w') as f_out:
                json.dump(entries, f_out, indent=4, ensure_ascii=False)
            logger.info(f"已生成Protenix JSON文件: {self.args.output}")
        except Exception as e:
            raise InputGeneratorError(f"写入JSON文件失败: {str(e)}") from e


def main() -> None:
    """主函数，解析命令行参数并执行相应命令"""
    parser = argparse.ArgumentParser(description='为Boltz-2或Protenix生成输入文件', formatter_class=argparse.ArgumentDefaultsHelpFormatter)
    subparsers = parser.add_subparsers(dest='command', required=True)

    # Boltz子命令
    boltz_parser = subparsers.add_parser('boltz', help='生成Boltz-2 YAML输入文件')
    BoltzCommand.add_arguments(boltz_parser)
    boltz_parser.set_defaults(command_class=BoltzCommand)

    # Protenix子命令
    protenix_parser = subparsers.add_parser('protenix', help='生成Protenix JSON输入文件')
    ProtenixCommand.add_arguments(protenix_parser)
    protenix_parser.set_defaults(command_class=ProtenixCommand)

    args = parser.parse_args()

    # 执行命令
    command = args.command_class(args)
    command.run()


if __name__ == '__main__':
    main()