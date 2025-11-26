import random
from pathlib import Path
from exceptions import InputGeneratorError


def generate_random_seed(seed_path: str, min_value: int = 101, max_value: int = 999999) -> int:
    """
    生成随机种子并写入文件。

    Args:
        seed_path (str): 种子文件保存路径。
        min_value (int): 随机种子最小值。
        max_value (int): 随机种子最大值。

    Returns:
        int: 生成的随机种子值。

    Raises:
        InputGeneratorError: 当写入种子文件失败时抛出。
    """
    seed = random.randint(min_value, max_value)
    try:
        Path(seed_path).parent.mkdir(parents=True, exist_ok=True)
        with open(seed_path, 'w') as f_seed:
            f_seed.write(str(seed))
        return seed
    except Exception as e:
        raise InputGeneratorError(f"写入种子文件失败: {seed_path}, 错误: {str(e)}", error_code=108)
