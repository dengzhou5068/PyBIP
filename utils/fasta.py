from typing import List
from exceptions import InputGeneratorError


def read_fasta(file_path: str) -> str:
    """
    读取FASTA文件并返回找到的第一个序列。

    Args:
        file_path (str): FASTA文件路径。

    Returns:
        str: 提取到的序列字符串。

    Raises:
        InputGeneratorError: 当FASTA文件未找到、无法读取或文件中未找到序列时抛出。
    """
    sequence_lines: List[str] = []
    try:
        with open(file_path, 'r') as f:
            for line in f:
                line = line.strip()
                if not line:  # 跳过空行
                    continue
                if line.startswith('>'):
                    if sequence_lines:  # 如果已经获取到序列，遇到下一个标题时停止
                        break
                    continue
                sequence_lines.append(line)
    except FileNotFoundError:
        raise InputGeneratorError(f"FASTA文件未找到: {file_path}", error_code=101)
    except Exception as e:
        raise InputGeneratorError(f"读取FASTA文件失败: {file_path}, 错误: {str(e)}", error_code=102)

    if not sequence_lines:
        raise InputGeneratorError(f"在FASTA文件中未找到序列: {file_path}", error_code=103)
    return ''.join(sequence_lines)
