class InputGeneratorError(Exception):
    """
    自定义异常类，用于表示输入文件生成过程中发生的错误。

    Attributes:
        message (str): 错误描述信息。
        error_code (int): 错误代码，便于分类处理。
    """
    def __init__(self, message: str, error_code: int = 1):
        self.message = message
        self.error_code = error_code
        super().__init__(self.message)

    def __str__(self) -> str:
        return f"[{self.error_code}] {self.message}"
