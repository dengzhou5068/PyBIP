import argparse
from pathlib import Path
from typing import Dict, List, Any, Optional, Tuple
from utils.fasta import read_fasta
from exceptions import InputGeneratorError


class BaseCommand:
    """
    命令基类，提供通用功能和接口定义。
    所有具体命令（如Boltz, Protenix）都应继承此类。
    """
    def __init__(self, args: argparse.Namespace):
        self.args = args

    @staticmethod
    def add_arguments(parser: argparse.ArgumentParser) -> None:
        """
        添加特定命令的参数。子类必须实现此方法。

        Args:
            parser (argparse.ArgumentParser): 参数解析器对象。
        """
        raise NotImplementedError("子类必须实现 add_arguments 方法来定义其命令行参数。")

    def run(self) -> None:
        """
        执行命令的主方法。子类必须实现此方法。
        """
        raise NotImplementedError("子类必须实现 run 方法来执行其特定逻辑。")

    def _parse_sequence_arg(self, sequence_arg_str: Optional[str], seq_type_key: str, id_prefix: str,
                           start_id: int, add_id: bool = True) -> List[Dict[str, Any]]:
        """
        解析命令行中的序列参数字符串（例如 "path:count,path2:count2"）。

        Args:
            sequence_arg_str (Optional[str]): 命令行参数字符串，例如 "file1.fasta:2,file2.fasta:3"。
            seq_type_key (str): 序列类型在输出字典中的键名 (e.g., 'protein', 'dna')。
            id_prefix (str): 序列ID的前缀 (e.g., 'P', 'D', 'R')。
            start_id (int): 用于生成唯一序列ID的起始数字 (仅当 add_id 为 True 时使用)。
            add_id (bool): 是否在序列字典中添加 'id' 字段。默认为 True。

        Returns:
            List[Dict[str, Any]]: 包含解析后的序列信息的列表。

        Raises:
            InputGeneratorError: 当序列格式错误或FASTA文件无法读取时抛出。
        """
        sequences: List[Dict[str, Any]] = []
        if sequence_arg_str:
            for item in sequence_arg_str.split(','):
                try:
                    path, count_str = item.strip().split(':')
                    count = int(count_str.strip())
                    if count <= 0:
                        raise ValueError("数量必须是正整数")
                    
                    seq = read_fasta(path.strip())
                    
                    item_data: Dict[str, Any] = {
                        'sequence': seq,
                        'count': count
                    }
                    if add_id:
                        item_data['id'] = f"{id_prefix}{start_id}"
                        start_id += 1 # 只有在添加ID时才递增ID计数器
                    
                    sequences.append({seq_type_key: item_data})
                except ValueError as e:
                    raise InputGeneratorError(
                        f"序列参数格式错误或数量无效 '{item}'，应为'路径:数量'且数量为正整数: {str(e)}",
                        error_code=202
                    ) from e
                except InputGeneratorError as e:
                    # Re-raise InputGeneratorError from read_fasta
                    raise InputGeneratorError(f"处理序列文件 '{path}' 失败: {e.message}", e.error_code) from e
        return sequences

    def _collect_sequences(self, add_id: bool = True) -> Tuple[List[Dict[str, Any]], int]:
        """
        收集并解析所有序列信息（蛋白质、DNA、RNA）。

        Args:
            add_id (bool): 是否在序列字典中添加 'id' 字段。默认为 True。

        Returns:
            Tuple[List[Dict[str, Any]], int]: 包含各类序列信息的列表，以及下一个可用的序列ID。
                                               如果 add_id 为 False，则返回的 int 值无意义。

        Raises:
            InputGeneratorError: 当未提供任何序列时抛出。
        """
        all_sequences: List[Dict[str, Any]] = []
        current_id = 1  # 用于生成唯一序列ID的计数器
        
        # 确定蛋白质序列的键名
        # Protenix 命令需要使用 'proteinChain'，其他命令使用 'protein'
        protein_key = 'proteinChain' if self.__class__.__name__ == 'ProtenixCommand' else 'protein'

        protein_seqs = self._parse_sequence_arg(self.args.protein, protein_key, 'P', current_id, add_id)
        if add_id:
            current_id += len(protein_seqs)

        dna_seqs = self._parse_sequence_arg(self.args.dna, 'dna', 'D', current_id, add_id)
        if add_id:
            current_id += len(dna_seqs)

        rna_seqs = self._parse_sequence_arg(self.args.rna, 'rna', 'R', current_id, add_id)
        if add_id:
            current_id += len(rna_seqs)

        all_sequences.extend(protein_seqs)
        all_sequences.extend(dna_seqs)
        all_sequences.extend(rna_seqs)

        if not all_sequences:
            raise InputGeneratorError("必须提供至少一个序列文件（--protein, --dna 或 --rna）", error_code=201)
        return all_sequences, current_id

    def _parse_ccd_ligands(self, add_id: bool = True) -> List[Dict[str, Any]]:
        """
        解析CCD配体参数。

        Args:
            add_id (bool): 是否在CCD配体字典中添加 'id' 字段。默认为 True。

        Returns:
            List[Dict[str, Any]]: CCD配体信息列表。

        Raises:
            InputGeneratorError: 当CCD配体格式错误时抛出。
        """
        ccd_ligands: List[Dict[str, Any]] = []
        if self.args.ccd:
            try:
                ligand_parts = self.args.ccd.split(',')
                for part in ligand_parts:
                    ligand_name, count_str = part.strip().split(':')
                    count = int(count_str.strip())
                    if count <= 0:
                        raise ValueError("数量必须是正整数")
                    
                    # Protenix 命令使用 'ligand'，其他命令使用 'ccd'
                    ligand_key = 'ligand' if self.__class__.__name__ == 'ProtenixCommand' else 'ccd'
                    ligand_data: Dict[str, Any] = {
                        ligand_key: ligand_name,
                        'count': count
                    }
                    if add_id:
                        ligand_data['id'] = ligand_name # Boltz 使用这个作为ID
                    ccd_ligands.append({'ligand': ligand_data})
            except ValueError as e:
                raise InputGeneratorError(
                    f"CCD配体参数格式错误或数量无效，请使用'配体CCD名称:个数'格式且数量为正整数: {str(e)}",
                    error_code=203
                ) from e
        return ccd_ligands

    def _parse_ions(self, add_id: bool = True) -> List[Dict[str, Any]]:
        """
        解析离子参数。

        Args:
            add_id (bool): 是否在离子字典中添加 'id' 字段。默认为 True。

        Returns:
            List[Dict[str, Any]]: 离子信息列表。

        Raises:
            InputGeneratorError: 当离子格式错误时抛出。
        """
        ions: List[Dict[str, Any]] = []
        if self.args.ion:
            try:
                ion_parts = self.args.ion.split(',')
                for part in ion_parts:
                    ion_name, count_str = part.strip().split(':')
                    count = int(count_str.strip())
                    if count <= 0:
                        raise ValueError("数量必须是正整数")
                    
                    # Protenix 命令使用 'ion'，格式与ligand相同
                    ion_data: Dict[str, Any] = {
                        'ion': ion_name,
                        'count': count
                    }
                    if add_id:
                        ion_data['id'] = ion_name # Boltz 使用这个作为ID
                    ions.append({'ion': ion_data})
            except ValueError as e:
                raise InputGeneratorError(
                    f"离子参数格式错误或数量无效，请使用'离子CCD名称:个数'格式且数量为正整数: {str(e)}",
                    error_code=204
                ) from e
        return ions

    def _get_first_sequence_stem(self) -> str:
        """
        从第一个提供的序列文件路径中提取文件名（不带扩展名）作为基础名称。

        Returns:
            str: 提取到的基础名称。

        Raises:
            InputGeneratorError: 当未提供任何序列文件时抛出。
        """
        sequence_args = [self.args.protein, self.args.dna, self.args.rna]
        for arg in sequence_args:
            if arg:
                # 只取第一个文件路径，例如 "file1.fasta:2,file2.fasta:3" -> "file1.fasta"
                first_item = arg.split(',')[0].strip()
                path = first_item.split(':')[0].strip()
                return Path(path).stem
        raise InputGeneratorError("未提供任何序列文件，无法确定基础名称。", error_code=204)

    def _get_all_sequence_stems(self) -> str:
        """
        从所有提供的序列文件路径中提取文件名（不带扩展名），用下划线连接作为基础名称。

        Returns:
            str: 所有序列文件基础名用下划线连接的字符串。

        Raises:
            InputGeneratorError: 当未提供任何序列文件时抛出。
        """
        stems: List[str] = []
        sequence_args = [self.args.protein, self.args.dna, self.args.rna]
        for arg in sequence_args:
            if arg:
                # 处理逗号分隔的多个文件路径
                for item in arg.split(','):
                    path = item.strip().split(':')[0].strip()
                    stems.append(Path(path).stem)
        if not stems:
            raise InputGeneratorError("未提供任何序列文件，无法确定基础名称。", error_code=204)
        return '_'.join(stems)
