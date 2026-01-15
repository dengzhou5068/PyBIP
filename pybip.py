#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
PyBIP - Boltz-2 (输出YAML格式) 和 Protenix 、Seedfold (输出JSON格式) 输入文件生成工具
"""

# 标准库导入
import argparse
import sys

# 第三方库导入，如果未安装，需要 pip install pyyaml
try:
    import yaml
except ImportError:
    print("Error: PyYAML is not installed. Please install it using 'pip install pyyaml'", file=sys.stderr)
    sys.exit(1)

# 导入异常类
from exceptions import InputGeneratorError

# 导入命令类
from commands import BoltzCommand, ProtenixCommand, SeedfoldCommand


# 命令行解析器
def create_parser() -> argparse.ArgumentParser:
    """
    创建命令行参数解析器。

    Returns:
        argparse.ArgumentParser: 配置好的参数解析器。
    """
    parser = argparse.ArgumentParser(
        description='为Boltz-2、Protenix或Seedfold生成输入文件',
        formatter_class=argparse.ArgumentDefaultsHelpFormatter
    )
    subparsers = parser.add_subparsers(
        dest='command',
        required=True,
        help='选择要生成的输入文件类型'
    )

    # Boltz子命令
    boltz_parser = subparsers.add_parser(
        'boltz',
        help='生成Boltz-2 YAML输入文件',
        formatter_class=argparse.ArgumentDefaultsHelpFormatter
    )
    BoltzCommand.add_arguments(boltz_parser)
    boltz_parser.set_defaults(command_class=BoltzCommand)

    # Protenix子命令
    protenix_parser = subparsers.add_parser(
        'protenix',
        help='生成Protenix JSON输入文件',
        formatter_class=argparse.ArgumentDefaultsHelpFormatter
    )
    ProtenixCommand.add_arguments(protenix_parser)
    protenix_parser.set_defaults(command_class=ProtenixCommand)

    # Seedfold子命令
    seedfold_parser = subparsers.add_parser(
        'seedfold',
        help='生成Seedfold JSON输入文件',
        formatter_class=argparse.ArgumentDefaultsHelpFormatter
    )
    SeedfoldCommand.add_arguments(seedfold_parser)
    seedfold_parser.set_defaults(command_class=SeedfoldCommand)

    return parser


# 主函数
def main() -> None:
    """
    主函数，解析命令行参数并执行相应命令。
    """
    parser = create_parser()
    args = parser.parse_args()

    try:
        # 执行命令
        command = args.command_class(args)
        command.run()
    except InputGeneratorError as e:
        print(f"操作失败: {e}", file=sys.stderr)
        sys.exit(e.error_code) # 使用自定义错误码退出
    except Exception as e:
        print(f"发生未知错误: {str(e)}", file=sys.stderr)
        sys.exit(1)


if __name__ == '__main__':
    main()