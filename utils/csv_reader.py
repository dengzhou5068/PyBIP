import csv
from typing import List, Dict
from exceptions import InputGeneratorError


def read_compound_csv(file_path: str) -> List[Dict[str, str]]:
    """
    读取包含化合物信息的CSV文件。

    Args:
        file_path (str): CSV文件路径。

    Returns:
        List[Dict[str, str]]: 化合物信息列表，每个元素为包含'id'和'smiles'的字典。

    Raises:
        InputGeneratorError: 当CSV文件未找到、无法读取、缺少必要列或未找到有效化合物数据时抛出。
    """
    compounds: List[Dict[str, str]] = []
    try:
        with open(file_path, 'r', newline='') as f:
            reader = csv.DictReader(f)
            # 检查是否存在必要的列
            required_columns = {'id', 'smiles'}
            if not reader.fieldnames or not required_columns.issubset(reader.fieldnames):
                missing = required_columns - set(reader.fieldnames or [])
                raise InputGeneratorError(f"CSV文件缺少必要的列: {', '.join(missing)}", error_code=104)

            for row_num, row in enumerate(reader, 2):  # 行号从2开始(标题行是1)
                compound_id = row.get('id', '').strip()
                smiles = row.get('smiles', '').strip()
                if not compound_id or not smiles:
                    continue
                compounds.append({'id': compound_id, 'smiles': smiles})

            if not compounds:
                raise InputGeneratorError(f"CSV文件 '{file_path}' 中未找到有效的化合物数据。", error_code=105)
            return compounds
    except FileNotFoundError:
        raise InputGeneratorError(f"CSV文件未找到: {file_path}", error_code=106)
    except Exception as e:
        raise InputGeneratorError(f"读取CSV文件失败: {file_path}, 错误: {str(e)}", error_code=107)
